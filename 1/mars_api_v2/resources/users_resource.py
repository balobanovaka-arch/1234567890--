from flask_restful import Resource, reqparse
from data import db_session
from data.users import User

parser = reqparse.RequestParser()
parser.add_argument('surname', type=str, required=True, help="Surname is required")
parser.add_argument('name', type=str, required=True, help="Name is required")
parser.add_argument('age', type=int, required=True, help="Age is required")
parser.add_argument('position', type=str, required=True, help="Position is required")
parser.add_argument('speciality', type=str, required=True, help="Speciality is required")
parser.add_argument('address', type=str, required=True, help="Address is required")
parser.add_argument('email', type=str, required=True, help="Email is required")
parser.add_argument('password', type=str, required=True, help="Password is required")
parser.add_argument('city_from', type=str, required=False, help="City of origin (optional)")

class UsersListResource(Resource):
    def get(self):
        session = db_session.create_session()
        users = session.query(User).all()
        result = []
        for user in users:
            result.append({
                'id': user.id,
                'surname': user.surname,
                'name': user.name,
                'age': user.age,
                'position': user.position,
                'speciality': user.speciality,
                'address': user.address,
                'email': user.email,
                'city_from': user.city_from,
                'hashed_password': user.hashed_password
            })
        return result, 200

    def post(self):
        args = parser.parse_args()
        session = db_session.create_session()
        if session.query(User).filter(User.email == args['email']).first():
            return {'error': 'Email already exists'}, 400
        try:
            user = User()
            user.surname = args['surname']
            user.name = args['name']
            user.age = args['age']
            user.position = args['position']
            user.speciality = args['speciality']
            user.address = args['address']
            user.email = args['email']
            user.city_from = args.get('city_from')
            user.set_password(args['password'])
            session.add(user)
            session.commit()
            return {
                'id': user.id,
                'surname': user.surname,
                'name': user.name,
                'age': user.age,
                'position': user.position,
                'speciality': user.speciality,
                'address': user.address,
                'email': user.email,
                'city_from': user.city_from,
                'hashed_password': user.hashed_password
            }, 201
        except Exception as e:
            return {'error': str(e)}, 400

class UsersResource(Resource):
    def get(self, user_id):
        session = db_session.create_session()
        user = session.query(User).get(user_id)
        if not user:
            return {'error': 'User not found'}, 404
        return {
            'id': user.id,
            'surname': user.surname,
            'name': user.name,
            'age': user.age,
            'position': user.position,
            'speciality': user.speciality,
            'address': user.address,
            'email': user.email,
            'city_from': user.city_from,
            'hashed_password': user.hashed_password
        }, 200

    def put(self, user_id):
        session = db_session.create_session()
        user = session.query(User).get(user_id)
        if not user:
            return {'error': 'User not found'}, 404
        data = reqparse.request.get_json()
        if not data:
            return {'error': 'Empty request'}, 400
        try:
            if 'surname' in data:
                user.surname = data['surname']
            if 'name' in data:
                user.name = data['name']
            if 'age' in data:
                user.age = int(data['age'])
            if 'position' in data:
                user.position = data['position']
            if 'speciality' in data:
                user.speciality = data['speciality']
            if 'address' in data:
                user.address = data['address']
            if 'email' in data:
                existing = session.query(User).filter(User.email == data['email'], User.id != user_id).first()
                if existing:
                    return {'error': 'Email already exists'}, 400
                user.email = data['email']
            if 'city_from' in data:
                user.city_from = data['city_from']
            if 'password' in data:
                user.set_password(data['password'])
            session.commit()
            return {
                'id': user.id,
                'surname': user.surname,
                'name': user.name,
                'age': user.age,
                'position': user.position,
                'speciality': user.speciality,
                'address': user.address,
                'email': user.email,
                'city_from': user.city_from,
                'hashed_password': user.hashed_password
            }, 200
        except (ValueError, TypeError):
            return {'error': 'Invalid data type'}, 400

    def delete(self, user_id):
        session = db_session.create_session()
        user = session.query(User).get(user_id)
        if not user:
            return {'error': 'User not found'}, 404
        session.delete(user)
        session.commit()
        return {'success': 'User deleted'}, 200