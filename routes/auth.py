from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models import db, User
import re

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """Validate password strength"""
    if len(password) < 6:
        return False, "Mật khẩu phải có ít nhất 6 ký tự"
    return True, "OK"

@auth_bp.route('/register', methods=['POST'])
def register():
    """Đăng ký tài khoản mới"""
    try:
        data = request.get_json()
        
        # Validate input data
        if not data:
            return jsonify({'error': 'Dữ liệu không hợp lệ'}), 400
        
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        # Validate required fields
        if not username:
            return jsonify({'error': 'Tên đăng nhập không được để trống'}), 400
        
        if not email:
            return jsonify({'error': 'Email không được để trống'}), 400
        
        if not password:
            return jsonify({'error': 'Mật khẩu không được để trống'}), 400
        
        # Validate email format
        if not validate_email(email):
            return jsonify({'error': 'Email không đúng định dạng'}), 400
        
        # Validate password strength
        is_valid, message = validate_password(password)
        if not is_valid:
            return jsonify({'error': message}), 400
        
        # Validate username length
        if len(username) < 3:
            return jsonify({'error': 'Tên đăng nhập phải có ít nhất 3 ký tự'}), 400
        
        if len(username) > 50:
            return jsonify({'error': 'Tên đăng nhập không được quá 50 ký tự'}), 400
        
        # Check if username already exists
        if User.query.filter_by(username=username).first():
            return jsonify({'error': 'Tên đăng nhập đã tồn tại'}), 400
        
        # Check if email already exists
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'Email đã được sử dụng'}), 400
        
        # Create new user
        user = User(username=username, email=email)
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'message': 'Đăng ký thành công',
            'user': user.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        print(f"Register error: {str(e)}")
        return jsonify({'error': 'Có lỗi xảy ra khi đăng ký'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Đăng nhập"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Dữ liệu không hợp lệ'}), 400
        
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        if not username or not password:
            return jsonify({'error': 'Tên đăng nhập và mật khẩu không được để trống'}), 400
        
        # Find user by username or email
        user = User.query.filter(
            (User.username == username) | (User.email == username)
        ).first()
        
        if not user or not user.check_password(password):
            return jsonify({'error': 'Tên đăng nhập hoặc mật khẩu không chính xác'}), 401
        
        # Create access token
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'message': 'Đăng nhập thành công',
            'access_token': access_token,
            'user': user.to_dict()
        }), 200
    
    except Exception as e:
        print(f"Login error: {str(e)}")
        return jsonify({'error': 'Có lỗi xảy ra khi đăng nhập'}), 500

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Lấy thông tin user hiện tại"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User không tồn tại'}), 404
        
        return jsonify({
            'user': user.to_dict()
        }), 200
    
    except Exception as e:
        print(f"Get current user error: {str(e)}")
        return jsonify({'error': 'Có lỗi xảy ra khi lấy thông tin user'}), 500

@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """Đổi mật khẩu"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User không tồn tại'}), 404
        
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Dữ liệu không hợp lệ'}), 400
        
        current_password = data.get('current_password', '')
        new_password = data.get('new_password', '')
        
        if not current_password or not new_password:
            return jsonify({'error': 'Vui lòng nhập đầy đủ mật khẩu hiện tại và mật khẩu mới'}), 400
        
        # Verify current password
        if not user.check_password(current_password):
            return jsonify({'error': 'Mật khẩu hiện tại không chính xác'}), 401
        
        # Validate new password
        is_valid, message = validate_password(new_password)
        if not is_valid:
            return jsonify({'error': message}), 400
        
        # Update password
        user.set_password(new_password)
        db.session.commit()
        
        return jsonify({
            'message': 'Đổi mật khẩu thành công'
        }), 200
    
    except Exception as e:
        db.session.rollback()
        print(f"Change password error: {str(e)}")
        return jsonify({'error': 'Có lỗi xảy ra khi đổi mật khẩu'}), 500
