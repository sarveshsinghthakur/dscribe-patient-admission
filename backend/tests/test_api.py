from datetime import timedelta
import pytest
from fastapi.testclient import TestClient
from backend.app.main import create_app
from backend.app.schemas import today_ist

@pytest.fixture
def client(tmp_path):
    app = create_app(f"sqlite:///{tmp_path / 'patients.db'}", seed_demo=False)
    with TestClient(app) as c: yield c

def payload(**changes):
    data = {"name":"Nila Thomas","age":34,"gender":"Female","ward":"General Ward","department":"Cardiology","doctor":"Dr. Maya Patel","admission_date":today_ist().isoformat(),"status":"Admitted"}
    data.update(changes); return data

def test_create_list_search_and_filters(client):
    first = client.post('/api/patients', json=payload()).json()
    client.post('/api/patients', json=payload(name='Aarav Sharma', ward='ICU', department='Neurology', doctor='Dr. Aarav Mehta'))
    assert first['name'] == 'Nila Thomas'
    assert len(client.get('/api/patients', params={'search':'nila'}).json()) == 1
    assert len(client.get('/api/patients', params={'ward':'ICU','department':'Neurology','doctor':'Dr. Aarav Mehta'}).json()) == 1

@pytest.mark.parametrize(('changes','field','text'), [
    ({'name':'Nila2'},'name','letters'), ({'name':' '},'name','required'),
    ({'age':-1},'age','between'), ({'age':121},'age','between'), ({'age':'34'},'age','whole number'),
    ({'gender':'X'},'gender','valid option'), ({'ward':'X'},'ward','valid option'),
    ({'department':'X'},'department','valid option'), ({'doctor':'X'},'doctor','valid option'),
    ({'admission_date':(today_ist()+timedelta(days=1)).isoformat()},'admission_date','future'),
])
def test_validation_rejects_bad_data(client, changes, field, text):
    response = client.post('/api/patients', json=payload(**changes))
    assert response.status_code == 422
    assert text in response.json()['fields'][field].lower()

def test_missing_required_fields(client):
    response=client.post('/api/patients', json={'name':'Nila Thomas'})
    assert response.status_code == 422 and 'age' in response.json()['fields']

def test_edit_discharge_delete(client):
    pid=client.post('/api/patients',json=payload()).json()['id']
    changed=client.put(f'/api/patients/{pid}',json=payload(name='Nila Joseph',age=35)).json()
    assert changed['name']=='Nila Joseph' and changed['age']==35
    assert client.patch(f'/api/patients/{pid}/discharge').json()['status']=='Discharged'
    assert client.delete(f'/api/patients/{pid}').status_code==200
    assert client.get('/api/patients').json()==[]

def test_sqlite_persists_after_app_restart(tmp_path):
    url=f"sqlite:///{tmp_path / 'persistent.db'}"
    with TestClient(create_app(url,seed_demo=False)) as first: created=first.post('/api/patients',json=payload()).json()
    with TestClient(create_app(url,seed_demo=False)) as second: saved=second.get('/api/patients').json()[0]
    assert saved['id']==created['id'] and saved['name']=='Nila Thomas'

def test_health_and_config(client):
    assert client.get('/api/health').json()=={'status':'ok'}
    assert {'genders','wards','departments','doctors','statuses'} <= client.get('/api/config').json().keys()
