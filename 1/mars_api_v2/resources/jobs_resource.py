from flask_restful import Resource, reqparse
from data import db_session
from data.jobs import Jobs
from datetime import datetime

parser = reqparse.RequestParser()
parser.add_argument('team_leader', type=int, required=True, help="team_leader is required")
parser.add_argument('job', type=str, required=True, help="job description is required")
parser.add_argument('work_size', type=int, required=True, help="work_size is required")
parser.add_argument('collaborators', type=str, required=True, help="collaborators is required")
parser.add_argument('start_date', type=str, required=True, help="start_date is required (YYYY-MM-DD)")
parser.add_argument('end_date', type=str, required=True, help="end_date is required (YYYY-MM-DD)")
parser.add_argument('is_finished', type=bool, required=True, help="is_finished is required")

def parse_date(date_str):
    return datetime.strptime(date_str, '%Y-%m-%d').date()

class JobsListResource(Resource):
    def get(self):
        session = db_session.create_session()
        jobs = session.query(Jobs).all()
        result = []
        for job in jobs:
            result.append({
                'id': job.id,
                'team_leader': job.team_leader,
                'job': job.job,
                'work_size': job.work_size,
                'collaborators': job.collaborators,
                'start_date': job.start_date.isoformat() if job.start_date else None,
                'end_date': job.end_date.isoformat() if job.end_date else None,
                'is_finished': job.is_finished
            })
        return result, 200

    def post(self):
        args = parser.parse_args()
        try:
            start_date = parse_date(args['start_date'])
            end_date = parse_date(args['end_date'])
        except ValueError:
            return {'error': 'Invalid date format. Use YYYY-MM-DD'}, 400
        session = db_session.create_session()
        job = Jobs()
        job.team_leader = args['team_leader']
        job.job = args['job']
        job.work_size = args['work_size']
        job.collaborators = args['collaborators']
        job.start_date = start_date
        job.end_date = end_date
        job.is_finished = args['is_finished']
        session.add(job)
        session.commit()
        return {
            'id': job.id,
            'team_leader': job.team_leader,
            'job': job.job,
            'work_size': job.work_size,
            'collaborators': job.collaborators,
            'start_date': job.start_date.isoformat(),
            'end_date': job.end_date.isoformat(),
            'is_finished': job.is_finished
        }, 201

class JobsResource(Resource):
    def get(self, job_id):
        session = db_session.create_session()
        job = session.query(Jobs).get(job_id)
        if not job:
            return {'error': 'Job not found'}, 404
        return {
            'id': job.id,
            'team_leader': job.team_leader,
            'job': job.job,
            'work_size': job.work_size,
            'collaborators': job.collaborators,
            'start_date': job.start_date.isoformat() if job.start_date else None,
            'end_date': job.end_date.isoformat() if job.end_date else None,
            'is_finished': job.is_finished
        }, 200

    def put(self, job_id):
        session = db_session.create_session()
        job = session.query(Jobs).get(job_id)
        if not job:
            return {'error': 'Job not found'}, 404
        data = reqparse.request.get_json()
        if not data:
            return {'error': 'Empty request'}, 400
        try:
            if 'team_leader' in data:
                job.team_leader = int(data['team_leader'])
            if 'job' in data:
                job.job = str(data['job'])
            if 'work_size' in data:
                job.work_size = int(data['work_size'])
            if 'collaborators' in data:
                job.collaborators = str(data['collaborators'])
            if 'start_date' in data:
                job.start_date = parse_date(data['start_date'])
            if 'end_date' in data:
                job.end_date = parse_date(data['end_date'])
            if 'is_finished' in data:
                job.is_finished = bool(data['is_finished'])
        except (ValueError, TypeError) as e:
            return {'error': f'Invalid data type or format: {str(e)}'}, 400
        session.commit()
        return {
            'id': job.id,
            'team_leader': job.team_leader,
            'job': job.job,
            'work_size': job.work_size,
            'collaborators': job.collaborators,
            'start_date': job.start_date.isoformat() if job.start_date else None,
            'end_date': job.end_date.isoformat() if job.end_date else None,
            'is_finished': job.is_finished
        }, 200

    def delete(self, job_id):
        session = db_session.create_session()
        job = session.query(Jobs).get(job_id)
        if not job:
            return {'error': 'Job not found'}, 404
        session.delete(job)
        session.commit()
        return {'success': 'Job deleted'}, 200