"""Basic tests for the Veyora application."""


def test_app_is_testing(app):
    """Verify that testing mode is enabled."""

    assert app.config["TESTING"] is True


def test_database_is_in_memory(app):
    """Verify that tests use an isolated database."""

    assert (
        app.config["SQLALCHEMY_DATABASE_URI"]
        == "sqlite:///:memory:"
    )