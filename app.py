from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, get_jwt_identity, jwt_required
from config import Config
 
app = Flask(__name__)
app.config.from_object(Config)
 
db = SQLAlchemy(app)
CORS(app)
jwt = JWTManager(app)
 
 
class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('User', 'Admin'), default='User')
 
class Category(db.Model):
    __tablename__ = "categories"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
 
class Product(db.Model):
    __tablename__ = "products"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
 
 
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    if User.query.filter_by(username=data["username"]).first():
        return jsonify({"error": "Username already exists"}), 409
    user = User(username=data["username"], password=data["password"], role=data.get("role", "User"))
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": "User registered", "id": user.id})
 
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data["username"], password=data["password"]).first()
    if not user:
        return jsonify({"error": "Invalid credentials"}), 401
    token = create_access_token(identity={"id": user.id, "role": user.role})
    return jsonify({"message": "Login successful", "token": token})
 
@app.route("/categories", methods=["POST"])
@jwt_required()
def add_category():
    user = get_jwt_identity()
    if user["role"] != "Admin":
        return jsonify({"error": "Unauthorized"}), 403
    data = request.get_json()
    category = Category(name=data["name"])
    db.session.add(category)
    db.session.commit()
    return jsonify({"message": "Category added", "id": category.id})
 
@app.route("/products", methods=["POST"])
@jwt_required()
def add_product():
    user = get_jwt_identity()
    if user["role"] != "Admin":
        return jsonify({"error": "Unauthorized"}), 403
    data = request.get_json()
    product = Product(
        name=data["name"],
        description=data.get("description"),
        price=data["price"],
        stock=data.get("stock", 0),
        category_id=data["category_id"]
    )
    db.session.add(product)
    db.session.commit()
    return jsonify({"message": "Product added", "id": product.id})
 
@app.route("/products", methods=["GET"])
def get_products():
    products = Product.query.all()
    result = [{
        "id": p.id,
        "name": p.name,
        "description": p.description,
        "price": p.price,
        "stock": p.stock,
        "category_id": p.category_id
    } for p in products]
    return jsonify(result)
 
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
 