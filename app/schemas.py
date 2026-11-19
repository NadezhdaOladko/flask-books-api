from marshmallow import (
    Schema,
    fields,
    validates_schema,
    ValidationError
)


class AuthorSchema(Schema):
    author_id = fields.Int(dump_only=True)
    first_name = fields.Str(required=True)
    last_name = fields.Str(required=True)
    middle_name = fields.Str(allow_none=True)


class BookSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True)
    author_id = fields.Int(load_only=True)
    author = fields.Nested(AuthorSchema)

    @validates_schema
    def validate_author(self, data, **kwargs):
        if ('author_id' in data) == ('author' in data):
            raise ValidationError(
                'Provide either author_id or author.'
            )