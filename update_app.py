import re

with open('app.py', 'r') as f:
    content = f.read()

parties_seeder = """
parties_col = db['parties']

# Seed initial parties
if parties_col.count_documents({}) == 0:
    parties_col.insert_many([
        {'code': 'BJP', 'name': 'Bharatiya Janata Party', 'icon': '🟠', 'gradient': 'linear-gradient(135deg, #ff9933 0%, #f97316 100%)', 'shadow': 'rgba(249, 115, 22, 0.4)'},
        {'code': 'INC', 'name': 'Indian National Congress', 'icon': '🔵', 'gradient': 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)', 'shadow': 'rgba(37, 99, 235, 0.4)'},
        {'code': 'AAP', 'name': 'Aam Aadmi Party', 'icon': '🟢', 'gradient': 'linear-gradient(135deg, #10b981 0%, #059669 100%)', 'shadow': 'rgba(16, 185, 129, 0.4)'}
    ])
"""
content = re.sub(r"votes_col = db\['votes'\]", "votes_col = db['votes']\n" + parties_seeder, content)

old_vote_post = "        valid_parties = ['BJP', 'INC', 'AAP', 'NOTA']"
new_vote_post = "        valid_parties = [p['code'] for p in parties_col.find()]"
content = content.replace(old_vote_post, new_vote_post)

old_vote_get = "    return render_template('vote.html', has_voted=has_voted, voter_name=session['user']['name'])"
new_vote_get = """    parties = list(parties_col.find({}, {'_id': 0}))
    return render_template('vote.html', has_voted=has_voted, voter_name=session['user']['name'], parties=parties)"""
content = content.replace(old_vote_get, new_vote_get)

add_party_route = """
@app.route('/admin/add_party', methods=['POST'])
def add_party():
    if not session.get('admin'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    data = request.json
    code = data.get('code', '').strip().upper()
    name = data.get('name', '').strip()
    icon = data.get('icon', '🚩')
    
    if not code or not name:
        return jsonify({'success': False, 'message': 'Party Code and Name are required.'}), 400
        
    if parties_col.find_one({'code': code}):
        return jsonify({'success': False, 'message': 'Party code already exists.'}), 400
        
    parties_col.insert_one({
        'code': code,
        'name': name,
        'icon': icon,
        'gradient': 'linear-gradient(135deg, #8b5cf6 0%, #6d28d9 100%)',
        'shadow': 'rgba(139, 92, 246, 0.4)'
    })
    
    return jsonify({'success': True, 'message': f'Party {code} added successfully!'})
"""
content = content.replace("@app.route('/logout')", add_party_route + "\n@app.route('/logout')")

with open('app.py', 'w') as f:
    f.write(content)
