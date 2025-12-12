# Generated manually to fix incorrect file_content values

from django.db import migrations, models


def forwards_fix_file_content(apps, schema_editor):
    KnowledgeDocument = apps.get_model('knowledge', 'KnowledgeDocument')
    for doc in KnowledgeDocument.objects.all():
        value = doc.file_content
        # Ensure the stored value is bytes-like; if not, reset to empty bytes
        if value is None:
            continue
        if not isinstance(value, (bytes, memoryview)):
            doc.file_content = b""
            doc.save(update_fields=["file_content"])


class Migration(migrations.Migration):

    dependencies = [
        ('knowledge', '0002_remove_knowledgedocument_file_and_more'),
    ]

    operations = [
        migrations.RunPython(forwards_fix_file_content, migrations.RunPython.noop),
    ]
