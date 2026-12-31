from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('shops', '0025_controlnotification_lumicashtransaction_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='productmedia',
            name='sha256',
            field=models.CharField(blank=True, db_index=True, max_length=64, null=True, unique=True),
        ),
        migrations.AddField(
            model_name='productmedia',
            name='mime_type',
            field=models.CharField(blank=True, default='', max_length=100),
        ),
        migrations.AddField(
            model_name='productmedia',
            name='size_bytes',
            field=models.PositiveBigIntegerField(default=0),
        ),
        migrations.AddField(
            model_name='productmedia',
            name='width',
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='productmedia',
            name='height',
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
    ]
