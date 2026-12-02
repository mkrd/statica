import unittest
from typing import Any, Literal

from statica import Statica
from statica.core import Field, FieldDescriptor

NAME_MIN_LENGTH = 2
NAME_MAX_LENGTH = 50
AGE_MIN_VALUE = 0
AGE_MAX_VALUE = 120


def registered_field_descriptor(
	model_class: type[Statica], field_name: str
) -> FieldDescriptor[Any]:
	return next(
		field_descriptor
		for field_descriptor in model_class.__field_descriptors__
		if field_descriptor.name == field_name
	)


class TestDescriptor(unittest.TestCase):
	def test_descriptor(self) -> None:
		class TestSubclass(Statica):
			x: int = Field()
			y: int = Field()

		class Test(Statica):
			data: str = Field()
			data_optional: int | None
			sub: TestSubclass = Field()

		d_data = registered_field_descriptor(Test, "data")
		self.assertIs(Test.data, d_data)
		self.assertIs(d_data.owner, Test)
		self.assertIs(d_data.expected_type, str)
		self.assertIsNone(d_data.statica_sub_class)

		d_data_optional = registered_field_descriptor(Test, "data_optional")
		self.assertIs(Test.data_optional, d_data_optional)
		self.assertIs(d_data_optional.owner, Test)
		self.assertEqual(d_data_optional.expected_type, int | None)
		self.assertIsNone(d_data_optional.statica_sub_class)

		d_sub = registered_field_descriptor(Test, "sub")
		self.assertIs(Test.sub, d_sub)
		self.assertIs(d_sub.owner, Test)
		self.assertIs(d_sub.expected_type, TestSubclass)
		self.assertIs(d_sub.statica_sub_class, TestSubclass)
		self.assertIsNotNone(d_sub.statica_sub_class)

	def test_descriptor_generic_list(self) -> None:
		"""Test descriptor metadata for list[int] field."""

		class Model(Statica):
			items: list[int] = Field()

		d = registered_field_descriptor(Model, "items")
		self.assertIs(Model.items, d)
		self.assertEqual(d.expected_type, list[int])
		self.assertIsNone(d.statica_sub_class)

	def test_descriptor_generic_dict(self) -> None:
		"""Test descriptor metadata for dict[str, int] field."""

		class Model(Statica):
			data: dict[str, int] = Field()

		d = registered_field_descriptor(Model, "data")
		self.assertIs(Model.data, d)
		self.assertEqual(d.expected_type, dict[str, int])
		self.assertIsNone(d.statica_sub_class)

	def test_descriptor_literal(self) -> None:
		"""Test descriptor metadata for Literal field."""

		class Model(Statica):
			status: Literal["active", "inactive"]

		d = registered_field_descriptor(Model, "status")
		self.assertIs(Model.status, d)
		self.assertIsNone(d.statica_sub_class)

	def test_descriptor_optional_statica_subclass(self) -> None:
		"""Test descriptor identifies Statica subclass in optional union."""

		class Inner(Statica):
			value: str

		class Outer(Statica):
			inner: Inner | None = Field()

		d = registered_field_descriptor(Outer, "inner")
		self.assertIs(Outer.inner, d)
		self.assertEqual(d.expected_type, Inner | None)
		self.assertIs(d.statica_sub_class, Inner)

	def test_descriptor_constraint_metadata(self) -> None:
		"""Test descriptor stores constraint metadata correctly."""

		class Model(Statica):
			name: str = Field(
				min_length=NAME_MIN_LENGTH,
				max_length=NAME_MAX_LENGTH,
				strip_whitespace=True,
			)
			age: int = Field(min_value=AGE_MIN_VALUE, max_value=AGE_MAX_VALUE)

		d_name = registered_field_descriptor(Model, "name")
		self.assertIs(Model.name, d_name)
		self.assertEqual(d_name.min_length, NAME_MIN_LENGTH)
		self.assertEqual(d_name.max_length, NAME_MAX_LENGTH)
		self.assertTrue(d_name.strip_whitespace)
		self.assertIsNone(d_name.min_value)
		self.assertIsNone(d_name.max_value)

		d_age = registered_field_descriptor(Model, "age")
		self.assertIs(Model.age, d_age)
		self.assertEqual(d_age.min_value, AGE_MIN_VALUE)
		self.assertEqual(d_age.max_value, AGE_MAX_VALUE)
		self.assertIsNone(d_age.min_length)
		self.assertIsNone(d_age.max_length)

	def test_descriptor_cast_to_metadata(self) -> None:
		"""Test descriptor stores cast_to callable."""

		class Model(Statica):
			num: int = Field(cast_to=int)

		d = registered_field_descriptor(Model, "num")
		self.assertIs(Model.num, d)
		self.assertIs(d.cast_to, int)

	def test_descriptor_alias_metadata(self) -> None:
		"""Test descriptor stores alias."""

		class Model(Statica):
			full_name: str = Field(alias="fullName")

		d = registered_field_descriptor(Model, "full_name")
		self.assertIs(Model.full_name, d)
		self.assertEqual(d.alias, "fullName")

	def test_descriptor_default_metadata(self) -> None:
		"""Test descriptor stores default values."""

		class Model(Statica):
			name: str = Field(default="unknown")
			count: int = Field(default=0)
			tags: list[str] = Field(default=[])

		d_name = registered_field_descriptor(Model, "name")
		d_count = registered_field_descriptor(Model, "count")
		d_tags = registered_field_descriptor(Model, "tags")
		self.assertIs(Model.name, d_name)
		self.assertIs(Model.count, d_count)
		self.assertIs(Model.tags, d_tags)
		self.assertEqual(d_name.default, "unknown")
		self.assertEqual(d_count.default, 0)
		self.assertEqual(d_tags.default, [])

	def test_descriptor_auto_created_without_field(self) -> None:
		"""Test that bare annotations get auto-wrapped in FieldDescriptor."""

		class Model(Statica):
			name: str

		d = registered_field_descriptor(Model, "name")
		self.assertIs(Model.name, d)
		self.assertIs(d.expected_type, str)
		self.assertIsNone(d.default)
		self.assertIsNone(d.min_length)
		self.assertIsNone(d.cast_to)
		self.assertIsNone(d.alias)

	def test_descriptor_complex_union(self) -> None:
		"""Test descriptor with multi-type union."""

		class Model(Statica):
			value: int | float | str | None

		d = registered_field_descriptor(Model, "value")
		self.assertIs(Model.value, d)
		self.assertIsNone(d.statica_sub_class)
