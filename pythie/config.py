# config.yaml
response_generators:
  - oracle.response_generators.template_generator
  - oracle.response_generators.contextual_generator

plugins:
  - oracle.plugins.example.astrology_plugin

language_mode: AUTO
admin:
  access_key: /admin_secret
