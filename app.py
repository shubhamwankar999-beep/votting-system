from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
import os, random, secrets
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = 'super_secret_key'

MONGO_URI = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/')
DB_NAME = os.environ.get('DB_NAME', 'voting_system')

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
voters_col = db['voters']
votes_col = db['votes']
parties_col = db['parties']
otp_col = db['otps']

# Ensure Unique Constraints
voters_col.create_index('voter_id', unique=True)
voters_col.create_index('aadhaar', unique=True)
try:
    voters_col.create_index('email', unique=True)
except: pass # In case some old docs don't have email yet

# Seed initial parties
if parties_col.count_documents({}) == 0:
    parties_col.insert_many([
        {'code': 'BJP', 'name': 'Bharatiya Janata Party', 'icon': '\U0001F7E4', 'gradient': 'linear-gradient(135deg, #ff9933 0%, #f97316 100%)', 'shadow': 'rgba(249, 115, 22, 0.4)'},
        {'code': 'INC', 'name': 'Indian National Congress', 'icon': '\U0001F535', 'gradient': 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)', 'shadow': 'rgba(37, 99, 235, 0.4)'},
        {'code': 'AAP', 'name': 'Aam Aadmi Party', 'icon': '\U0001F7E2', 'gradient': 'linear-gradient(135deg, #10b981 0%, #059669 100%)', 'shadow': 'rgba(16, 185, 129, 0.4)'}
    ])

@app.route('/')
def index():
    if 'user' in session:
        return redirect(url_for('vote_page'))
    return redirect(url_for('login_page'))

@app.route('/login', methods=['GET', 'POST'])
def login_page():
    if request.method == 'GET':
        return render_template('login.html')
    data = request.json
    uid = data.get('voter_id')
    pwd = data.get('password')
    
    # Secure Admin Access from PRD
    ADMIN_ID = os.environ.get('ADMIN_VOTER_ID', 'ADMIN123')
    ADMIN_PASS = os.environ.get('ADMIN_PASSWORD', 'adminpass')
    
    user_data = None
    if uid == ADMIN_ID and pwd == ADMIN_PASS:
        user_data = {'voter_id': ADMIN_ID, 'name': 'Administrator', 'is_admin': True, 'email': 'admin@bharatvote.gov.in'}
    else:
        voter = voters_col.find_one({'voter_id': uid})
        if voter and check_password_hash(voter['password'], pwd):
            user_data = {'voter_id': uid, 'name': voter.get('name'), 'is_admin': False, 'email': voter.get('email', 'voter@example.com')}
            
    if user_data:
        # Step 1 Success: Generate OTP
        otp = "".join([str(random.randint(0, 9)) for _ in range(6)])
        expiry = datetime.now() + timedelta(minutes=10)
        
        # Store OTP
        otp_col.update_one(
            {'voter_id': uid},
            {'$set': {'otp': otp, 'expiry': expiry, 'user_info': user_data}},
            upsert=True
        )
        
        print(f"\n[INTERNAL] OTP for {uid} ({user_data['email']}): {otp} (Valid for 10 min)\n")
        return jsonify({
            'success': True, 
            'otp_required': True, 
            'message': f"Encryption key sent to {user_data['email'][:2]}***@{user_data['email'].split('@')[-1]}. [DEMO ONLY] Your OTP is: {otp}"
        })
        
    return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

@app.route('/login/verify', methods=['POST'])
def verify_otp():
    data = request.json
    uid = data.get('voter_id')
    user_otp = data.get('otp')
    
    record = otp_col.find_one({'voter_id': uid})
    if not record:
        return jsonify({'success': False, 'message': 'Session expired. Please login again.'}), 400
        
    if datetime.now() > record['expiry']:
        otp_col.delete_one({'voter_id': uid})
        return jsonify({'success': False, 'message': 'OTP expired.'}), 400
        
    if record['otp'] == user_otp:
        user_info = record['user_info']
        if user_info.get('is_admin'):
            session['admin'] = True
        else:
            session['user'] = {'voter_id': user_info['voter_id'], 'name': user_info['name']}
            
        otp_col.delete_one({'voter_id': uid})
        return jsonify({'success': True, 'redirect': '/admin' if user_info.get('is_admin') else '/vote'})
        
    return jsonify({'success': False, 'message': 'Invalid OTP code.'}), 401

@app.route('/register', methods=['GET', 'POST'])
def register_page():
    if request.method == 'GET':
        return render_template('register.html')
    data = request.json
    uid = data.get('voter_id')
    pwd = data.get('password')
    dob = data.get('dob')
    
    if not uid or not pwd or not dob:
        return jsonify({'success': False, 'message': 'All fields are required'}), 400
        
    # Backend Age Validation
    try:
        birth_date = datetime.strptime(dob, '%Y-%m-%d')
        today = datetime.today()
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        if age < 18:
            return jsonify({'success': False, 'message': 'You must be at least 18 years old to register.'}), 400
    except ValueError:
        return jsonify({'success': False, 'message': 'Invalid date format'}), 400

    if voters_col.find_one({'voter_id': uid}):
        return jsonify({'success': False, 'message': 'Voter ID already registered'}), 400
    
    if voters_col.find_one({'aadhaar': data.get('aadhaar')}):
        return jsonify({'success': False, 'message': 'This Aadhaar number is already registered.'}), 400

    if data.get('email') and voters_col.find_one({'email': data.get('email')}):
        return jsonify({'success': False, 'message': 'Email address already in use.'}), 400
        
    # Hash password before storage
    data['password'] = generate_password_hash(pwd)
    voters_col.insert_one(data)
    return jsonify({'success': True, 'message': 'Registration successful'})

@app.route('/vote', methods=['GET', 'POST'])
def vote_page():
    if 'user' not in session:
        return redirect(url_for('login_page'))
    
    uid = session['user']['voter_id']
    has_voted = votes_col.find_one({'voter_id': uid}) is not None
    
    if request.method == 'GET':
        parties = list(parties_col.find({}, {'_id': 0}))
        return render_template('vote.html', has_voted=has_voted, voter_name=session['user']['name'], parties=parties)
    
    # POST
    if has_voted:
        return jsonify({'success': False, 'message': 'You have already voted'}), 400
    
    data = request.json
    party = data.get('party')
    
    valid_parties = [p['code'] for p in parties_col.find()]
    if party not in valid_parties:
        return jsonify({'success': False, 'message': 'Invalid party selection'}), 400
        
    votes_col.insert_one({'voter_id': uid, 'party': party})
    return jsonify({'success': True, 'message': 'Vote recorded successfully'})

@app.route('/admin')
def admin_page():
    if not session.get('admin'):
        return redirect(url_for('login_page'))
        
    vote_data = list(votes_col.find({}, {'_id': 0, 'party': 1}))
    total_votes = len(vote_data)
    results = {}
    winner = "N/A"
    max_votes = 0
    
    for v in vote_data:
        party = v.get('party')
        results[party] = results.get(party, 0) + 1
        if results[party] > max_votes:
            max_votes = results[party]
            winner = party
            
    parties = list(parties_col.find({}, {'_id': 0}))
    return render_template('admin.html', results=results, total_votes=total_votes, winner=winner, parties=parties)

@app.route('/admin/add_party', methods=['POST'])
def add_party():
    if not session.get('admin'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    data = request.json
    code = data.get('code', '').strip().upper()
    name = data.get('name', '').strip()
    icon = data.get('icon', '\u2691')
    
    if not code or not name:
        return jsonify({'success': False, 'message': 'Party Code and Name are required'}), 400
        
    if parties_col.find_one({'code': code}):
        return jsonify({'success': False, 'message': 'Party code already exists'}), 400
        
    parties_col.insert_one({
        'code': code,
        'name': name,
        'icon': icon,
        'gradient': 'linear-gradient(135deg, #8b5cf6 0%, #6d28d9 100%)',
        'shadow': 'rgba(139, 92, 246, 0.4)'
    })
    return jsonify({'success': True, 'message': f'Party {code} added successfully'})

@app.route('/admin/delete_party', methods=['DELETE'])
def delete_party():
    if not session.get('admin'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    code = request.json.get('code')
    if not code:
        return jsonify({'success': False, 'message': 'Party code is required'}), 400
    
    # Party deletion is now allowed for all parties

    parties_col.delete_one({'code': code})
    return jsonify({'success': True, 'message': f'Party {code} deleted successfully'})

@app.route('/reset', methods=['POST'])
def reset_system():
    if not session.get('admin'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    votes_col.delete_many({})
    return jsonify({'success': True, 'message': 'All votes cleared successfully'})

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login_page'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
