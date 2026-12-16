import os

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

db_user = os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD")
db_host = os.getenv("DB_HOST", "localhost")
db_port = os.getenv("DB_PORT", "5432")
db_name = os.getenv("DB_NAME")

if not all([db_user, db_password, db_name]):
    raise RuntimeError("Database environment variables are missing")

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"postgresql+psycopg://{db_user}:{db_password}"
    f"@{db_host}:{db_port}/{db_name}"
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# Employee database model
class Employee(db.Model):
    __tablename__ = "employees"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    department = db.Column(db.String(100), nullable=False)
    salary = db.Column(db.Float, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "department": self.department,
            "salary": self.salary
        }


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "application": "Employee Management System",
        "status": "Running",
        "version": "1.0"
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/db-health", methods=["GET"])
def db_health():
    try:
        db.session.execute(db.text("SELECT 1"))
        return jsonify({
            "application": "Employee Management System",
            "database": "connected",
            "status": "healthy"
        }), 200
    except Exception:
        db.session.rollback()
        app.logger.exception("Database health check failed")
        return jsonify({
            "database": "disconnected",
            "status": "unhealthy"
        }), 503


# CREATE employee
@app.route("/employees", methods=["POST"])
def create_employee():
    data = request.get_json(silent=True) or {}

    required = ["name", "email", "department"]

    if not all(data.get(field) for field in required):
        return jsonify({
            "error": "name, email and department are required"
        }), 400

    if Employee.query.filter_by(email=data["email"]).first():
        return jsonify({"error": "Email already exists"}), 409

    try:
        salary = data.get("salary")
        if salary is not None:
            salary = float(salary)
            if salary < 0:
                return jsonify({"error": "Salary cannot be negative"}), 400

        employee = Employee(
            name=data["name"],
            email=data["email"],
            department=data["department"],
            salary=salary
        )

        db.session.add(employee)
        db.session.commit()

        return jsonify(employee.to_dict()), 201

    except (TypeError, ValueError):
        db.session.rollback()
        return jsonify({"error": "Invalid salary value"}), 400


# READ all employees
@app.route("/employees", methods=["GET"])
def get_employees():
    employees = Employee.query.order_by(Employee.id).all()

    return jsonify({
        "employees": [employee.to_dict() for employee in employees]
    }), 200


# READ employee by ID
@app.route("/employees/<int:employee_id>", methods=["GET"])
def get_employee(employee_id):
    employee = db.session.get(Employee, employee_id)

    if employee is None:
        return jsonify({"error": "Employee not found"}), 404

    return jsonify(employee.to_dict()), 200


# UPDATE employee
@app.route("/employees/<int:employee_id>", methods=["PUT"])
def update_employee(employee_id):
    employee = db.session.get(Employee, employee_id)

    if employee is None:
        return jsonify({"error": "Employee not found"}), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({"error": "JSON body is required"}), 400

    for field in ["name", "email", "department"]:
        if field in data:
            if not isinstance(data[field], str) or not data[field].strip():
                return jsonify({"error": f"Invalid {field}"}), 400
            setattr(employee, field, data[field].strip())

    if "salary" in data:
        try:
            salary = float(data["salary"])
            if salary < 0:
                return jsonify({"error": "Salary cannot be negative"}), 400
            employee.salary = salary
        except (TypeError, ValueError):
            return jsonify({"error": "Invalid salary value"}), 400

    duplicate = Employee.query.filter(
        Employee.email == employee.email,
        Employee.id != employee_id
    ).first()

    if duplicate:
        return jsonify({"error": "Email already exists"}), 409

    try:
        db.session.commit()
        return jsonify(employee.to_dict()), 200
    except Exception:
        db.session.rollback()
        app.logger.exception("Employee update failed")
        return jsonify({"error": "Could not update employee"}), 500


# DELETE employee
@app.route("/employees/<int:employee_id>", methods=["DELETE"])
def delete_employee(employee_id):
    employee = db.session.get(Employee, employee_id)

    if employee is None:
        return jsonify({"error": "Employee not found"}), 404

    db.session.delete(employee)
    db.session.commit()

    return jsonify({
        "message": "Employee deleted successfully",
        "id": employee_id
    }), 200


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(host="0.0.0.0", port=5000, debug=True)
