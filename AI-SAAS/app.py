from flask import Flask, request, jsonify, render_template
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_cors import CORS
from backend.database import init_db, get_user_by_id, save_generation, get_user_generations
from backend.auth import register_user, login_user
from backend.credits import check_credits, deduct_credit
from backend.gemini import generate_content
from dotenv import load_dotenv
import os

load_dotenv()

# ✅ Template folder frontend set kiya
app = Flask(__name__, template_folder='frontend')
CORS(app)

app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET', 'super-secret-key-change-this')
jwt = JWTManager(app)

init_db()

# ─────────────────────────────
# Pages
# ─────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

# ─────────────────────────────
# Auth Routes
# ─────────────────────────────

@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.json
        name = data.get('name', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '').strip()

        if not all([name, email, password]):
            return jsonify({'success': False, 'error': 'All fields required'}), 400

        success, message = register_user(name, email, password)
        if success:
            return jsonify({'success': True, 'message': message})
        return jsonify({'success': False, 'error': message}), 400

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.json
        email = data.get('email', '').strip()
        password = data.get('password', '').strip()

        if not all([email, password]):
            return jsonify({'success': False, 'error': 'Email and password required'}), 400

        success, result = login_user(email, password)
        if not success:
            return jsonify({'success': False, 'error': result}), 401

        user = result
        token = create_access_token(identity=str(user[0]))

        return jsonify({
            'success': True,
            'token': token,
            'user': {
                'id': user[0],
                'name': user[1],
                'email': user[2],
                'plan': user[4],
                'credits': user[5]
            }
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/me', methods=['GET'])
@jwt_required()
def me():
    try:
        user_id = int(get_jwt_identity())
        user = get_user_by_id(user_id)

        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404

        return jsonify({
            'success': True,
            'user': {
                'id': user[0],
                'name': user[1],
                'email': user[2],
                'plan': user[4],
                'credits': user[5]
            }
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ─────────────────────────────
# Generation Routes
# ─────────────────────────────

@app.route('/api/generate', methods=['POST'])
@jwt_required()
def generate():
    try:
        user_id = int(get_jwt_identity())

        # Check credits
        credits = check_credits(user_id)
        if credits <= 0:
            return jsonify({
                'success': False,
                'error': 'No credits left! Please upgrade your plan'
            }), 403

        data = request.json
        gen_type = data.get('type', '').strip()
        topic = data.get('topic', '').strip()

        if not all([gen_type, topic]):
            return jsonify({'success': False, 'error': 'Type and topic required'}), 400

        # Generate content
        result = generate_content(gen_type, topic)

        # Deduct credit
        deduct_credit(user_id)

        # Save generation
        save_generation(user_id, gen_type, topic, result)

        # Get updated credits
        updated_credits = check_credits(user_id)

        return jsonify({
            'success': True,
            'result': result,
            'credits_remaining': updated_credits
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/history', methods=['GET'])
@jwt_required()
def history():
    try:
        user_id = int(get_jwt_identity())
        generations = get_user_generations(user_id)

        return jsonify({
            'success': True,
            'history': [
                {
                    'type': g[0],
                    'prompt': g[1],
                    'result': g[2],
                    'credits_used': g[3],
                    'created_at': g[4]
                }
                for g in generations
            ]
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ─────────────────────────────
# Run
# ─────────────────────────────

if __name__ == '__main__':
    app.run(debug=False, use_reloader=False, port=5000)