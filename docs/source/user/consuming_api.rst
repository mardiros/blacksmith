Consuming API
=============

Now the :ref:`client has been instanciated<instanciating_clients>`,
:ref:`registered resources<register_resources>` can be consumed.

Consume what is registered
~~~~~~~~~~~~~~~~~~~~~~~~~~

Reusing the previously registered resource below, an instanciated client
can consume only the registered route of that resource.

.. literalinclude:: register_routes_02.py

It means that here that che client can consume the **collection_get** and
the **get** method of the resource. The typing system will proposed other
methods, such as **post** but the ``"POST"`` schema has not been regitered,
and will raise an error.

In REST, the ``~`` is widely used to do a like operator, to produce a
querystring such as `?~name=...`, the parameter ``SearchItem`` as below:

.. code-block::

   items = await cli.item.collection_get({"~name": "..."})


.. note::

   The kwargs syntax ``SearchItem(**{"~name": "..."})`` can also be used.


Using default
~~~~~~~~~~~~~

All fields may use a default or a default factory that are serialized in http request.

.. code-block::

   class Dummy(Request):
      x_message_type: str = HeaderField(default="Foo", alias="X-Message-Type")
      created_at: float = PostBodyField(default_factory=time.time, alias="X-Timestamp")

In this code, the header ``X-Timestamp`` will contains float of, ``time.time()`` result.
And the `X-Message-Type` is sent with foo.

.. _dealing_with_none:

Dealing with null values
~~~~~~~~~~~~~~~~~~~~~~~~

Lots of api will use an explicit null to patch a resource, and missing values
are not patched at all. In blacksmith, explicit ``None`` are converted with
null, but implicit ``None`` are not serialized to http request.

See example below:

.. code-block::
   from blacksmith import URLSlug, PathInfoField, PostBodyField, Request, register

   class PatchDummy(Request):
      name: URLSlug = PathInfoField()
      state: str | None = PostBodyField(None)
      country: str | None = PostBodyField(None)

   register(
      client_name="api",
      resource="dummy",
      service="api",
      version="v1",
      path="/dummies/{name}",
      contract={
         "PATCH": (PatchDummy, None),
      },
   )

   sd = SyncStaticDiscovery({("api", None): "http://srv:8000/"})
   cli = SyncClientFactory(sd)
   api = cli("api")

   # this call api call will patch the state to `null`
   # but the ``country`` is not send in the request.

   api.patch({"name": "foo", "state": None})


.. important::

   Default values are always sent, so imagine the following example

   .. code-block::
      from blacksmith import URLSlug, PathInfoField, PostBodyField, Request

      class PatchDummy(Request):
         name: URLSlug = PathInfoField()
         state: str | None = PostBodyField()
         country: str | None = PostBodyField(default="FR")

   In that case, the **PATCH** will always sent a default country.

   ``api.patch({"name": "foo", "state": None, "country": None})`` will
   sent a ``None`` value for country.

   **default values has to be used sparingly**.


Path variable types
~~~~~~~~~~~~~~~~~~~

:class:`blacksmith.PathInfoField` is used to declare variables in a resource path.

For example, when a type is declarPath variable types
~~~~~~~~~~~~~~~~~~~

:class:`blacksmith.PathInfoField` is used to replace type in a resource.

for example when a type name is used `name` as an PathInfoField,
it has to be present in the route url pattern, enclosed by curly brace.
i.e.: `{name}`.

There are 2 pydantic annotated types added in blacksmith API to avoid
security issue with this kind of variable. the :class:`blacksmith.URLPathSegment`
and the :class:`blacksmith.URLSlug`.

``URLPathSegment`` will not allow path traversal such as ``../users/123``
which can lead to consume another resources from a path, and ``URLSlug`` which
forbid all url query separators.

``PathInfoField`` named ``name``, the corresponding resource URL pattern must contain
a matching placeholder enclosed in curly braces: ``{name}``.

The Blacksmith API provides two Pydantic annotated types to help prevent URL-related security issues: :class:`blacksmith.URLPathSegment` and :class:`blacksmith.URLSlug`.

- ``URLPathSegment`` allows path segments but rejects parent-directory
traversal sequences such as ``../users/123``, which could otherwise allow
access to unintended resources.

- ``URLSlug`` is more restrictive and additionally forbids URL delimiters
such as ``/``, ``?``, and ``#``.
