from django.apps import AppConfig


class MysoicalConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'mysoical'
    def ready(self):
        import mysoical.signals
