import re

with open('static/js/main.js', 'r', encoding='utf-8') as f:
    js_content = f.read()

add_party_js = """
    // 4. Add Party Handler
    const addPartyForm = document.getElementById('addPartyForm');
    if (addPartyForm) {
        addPartyForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const btn = addPartyForm.querySelector('button');
            btn.disabled = true;
            btn.textContent = 'Adding...';

            const data = {
                code: document.getElementById('partyCode').value.trim().toUpperCase(),
                name: document.getElementById('partyName').value.trim(),
                icon: document.getElementById('partyIcon').value.trim()
            };

            try {
                const res = await fetch('/admin/add_party', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                });
                const result = await res.json();
                if (result.success) {
                    UI.toast('✅ ' + result.message);
                    setTimeout(() => location.reload(), 1500);
                } else {
                    UI.toast(result.message, 'error');
                    btn.disabled = false;
                    btn.textContent = 'Add Party';
                }
            } catch (err) {
                UI.toast('Add party failed: Network error', 'error');
                btn.disabled = false;
                btn.textContent = 'Add Party';
            }
        });
    }
"""

if '// 4. Add Party Handler' not in js_content:
    js_content = js_content.replace('    // 3. Login Handler', add_party_js + '\n    // 3. Login Handler')

with open('static/js/main.js', 'w', encoding='utf-8') as f:
    f.write(js_content)
