
from django.db import models
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey


class TaggedItemManager(models.Manager):
    pass


class tag(models.Model):
    label = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return str(self.label)


class TaggedItem(models.Model):
    objects = TaggedItemManager()

    tag = models.ForeignKey(
        tag,
        on_delete=models.CASCADE,
        related_name="tagged_items"
    )

    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE
    )

    object_id = models.PositiveIntegerField()

    content_object = GenericForeignKey(
        "content_type",
        "object_id"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tag", "content_type", "object_id"],
                name="unique_tagged_item"
            )
        ]

    def __str__(self):
        return f"{self.tag.label} - {self.content_object}"  # pylint: disable=no-member
