from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('accounts', '0005_account_notification_preferences')]

    operations = [
        migrations.AddField(
            model_name='account',
            name='preferred_language',
            field=models.CharField(
                choices=[('fr', 'Français'), ('en', 'English'), ('rn', 'Kirundi')],
                default='fr',
                max_length=5,
            ),
        ),
    ]
