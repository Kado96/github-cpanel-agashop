from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('accounts', '0004_alter_account_phone_number')]

    operations = [
        migrations.AddField(
            model_name='account', name='notification_internal_enabled',
            field=models.BooleanField(default=True),
        ),
        migrations.AddField(
            model_name='account', name='notification_email_enabled',
            field=models.BooleanField(default=True),
        ),
        migrations.AddField(
            model_name='account', name='notification_sms_enabled',
            field=models.BooleanField(default=True),
        ),
    ]
