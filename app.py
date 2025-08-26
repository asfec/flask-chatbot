from flask import Flask, render_template, send_from_directory
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_migrate import Migrate
from config import Config
from models import db
from routes.auth import auth_bp
from routes.chat import chat_bp

def create_app():
    """Factory function để tạo Flask app"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(Config)
    
    # Initialize extensions
    db.init_app(app)
    jwt = JWTManager(app)
    cors = CORS(app, origins=Config.CORS_ORIGINS)
    migrate = Migrate(app, db)
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(chat_bp)
    
    # JWT error handlers
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return {'error': 'Token đã hết hạn', 'message': 'The token has expired'}, 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return {'error': 'Token không hợp lệ', 'message': 'Invalid token'}, 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return {'error': 'Cần token để truy cập', 'message': 'Authorization token is required'}, 401
    
    # Main routes
    @app.route('/')
    def index():
        """Trang chủ - chuyển hướng đến login nếu chưa đăng nhập"""
        return render_template('index.html')
    
    @app.route('/login')
    def login_page():
        """Trang đăng nhập"""
        return render_template('login.html')
    
    @app.route('/register')
    def register_page():
        """Trang đăng ký"""
        return render_template('register.html')
    
    @app.route('/chat')
    def chat_page():
        """Trang chat - yêu cầu đăng nhập"""
        return render_template('chat.html')
    
    # Serve static files
    @app.route('/static/<path:filename>')
    def static_files(filename):
        return send_from_directory('static', filename)
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        return {'status': 'OK', 'message': 'Server is running'}, 200
    
    # Create tables
    with app.app_context():
        db.create_all()
    
    return app

if __name__ == '__main__':
    app = create_app()
    print("🚀 Flask Chatbot Server is starting...")
    print("📍 Access the application at: http://localhost:5000")
    print("🔑 Make sure to configure your Gemini API key in config.py")
    print("🗄️  Make sure MySQL server is running and database is created")
    app.run(debug=True, host='0.0.0.0', port=5000)
