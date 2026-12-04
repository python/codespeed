from django.db import migrations, models


def legacy_to_classic(apps, schema_editor):
    apps.get_model('codespeed', 'Benchmark').objects.filter(
        source='legacy').update(source='classic')


def _classic_to_legacy(apps, schema_editor):
    apps.get_model('codespeed', 'Benchmark').objects.filter(
        source='classic').update(source='legacy')


class Migration(migrations.Migration):

    dependencies = [
        ('codespeed', '0008_alter_revision_tag'),
    ]

    operations = [
        migrations.AlterField(
            model_name='benchmark',
            name='source',
            field=models.CharField(
                choices=[('classic', 'classic'), ('pyperformance', 'PyPerformance')],
                default='classic', max_length=14),
        ),
        migrations.RunPython(legacy_to_classic, _classic_to_legacy),
    ]
