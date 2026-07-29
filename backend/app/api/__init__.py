from app import models as models_module
from app.api.crud_factory import make_crud_blueprint
from app.api.dashboards import dashboards_bp
from app.api.documents import documents_bp
from app.api.eligibility import eligibility_bp
from app.api.progress import progress_bp
from app.api.reports import reports_bp
from app.api.role_permissions import role_permissions_bp
from app.api.users import users_bp
from app.api.workflow_actions import workflow_bp
from app.auth.routes import auth_bp

# These resources have hand-written blueprints with extra business logic /
# security handling, so they are skipped when auto-generating generic CRUD.
_HANDWRITTEN_TABLES = {"users", "role_permissions"}


def register_api(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(role_permissions_bp)
    app.register_blueprint(workflow_bp)
    app.register_blueprint(eligibility_bp)
    app.register_blueprint(documents_bp)
    app.register_blueprint(progress_bp)
    app.register_blueprint(dashboards_bp)
    app.register_blueprint(reports_bp)

    for model_name in models_module.__all__:
        model = getattr(models_module, model_name)
        table_name = model.__tablename__
        if table_name in _HANDWRITTEN_TABLES:
            continue

        pk_columns = list(model.__table__.primary_key.columns)
        if len(pk_columns) != 1:
            continue  # composite-key tables need a dedicated blueprint

        blueprint = make_crud_blueprint(table_name, model, pk_columns[0].name)
        app.register_blueprint(blueprint)
