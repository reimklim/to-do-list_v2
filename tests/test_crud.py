import pytest
import app
from app import app as flask_app

#@pytest.mark.xfail(reason='Пробное')
def test_read():
    client = flask_app.run()
    app.init_data_file()
    response = client.get('/api/tasks')
    assert response.status_code == 200