# Contributing to OGRDB

This guide is for contributors and coding agents making changes to OGRDB. Keep
changes focused, follow the existing patterns in the relevant domain, and verify
them with the narrowest applicable checks before running the full suite.

## Project structure and architecture

OGRDB is a Flask application for managing immunoglobulin germline reference
databases. The application setup and shared extensions live in `head.py`;
`app.py` creates the app, initializes integrations and models, and imports the
route modules. Most application routes are organized by domain under `ogrdb/`
and use the shared Flask app directly rather than Flask blueprints. The API
endpoints are an exception: they are registered as blueprints under `/api` and
`/api_v2`.

The main areas are:

- `ogrdb/`: domain routes and application logic, including sequence,
  submission, germline-set, VDJbase, and genotype-statistics features.
- `db/`: SQLAlchemy models, custom table classes, and database helpers.
- `forms/`: Flask-WTF forms and form helpers.
- `templates/` and `static/`: Jinja templates, styles, and browser assets.
- `schema/`: source YAML schemas, API specifications, and schema-related
  utilities.
- `migrations/`: Flask-Migrate/Alembic database migrations.
- `tests/`: pytest, Flask test-client, and Playwright coverage.

Use the existing app setup and domain module patterns. Keep route registration
consistent with `app.py`; avoid introducing a new routing or model pattern
without a concrete need.

## Runtime and dependency versions

The Flask stack upgrade described in
[`FLASK_UPGRADE_PLAN.md`](FLASK_UPGRADE_PLAN.md) has been executed. The current
pins in [`requirements.txt`](requirements.txt) and CI configuration are the
source of truth; the plan records earlier target versions and may not reflect
later pin updates.

The project is tested in the `ogre314` Conda environment on Python 3.14. The
Playwright CI workflow also uses Python 3.14. Key current versions include:

| Component | Current version |
| --- | --- |
| Python | 3.14 (test/CI environment) |
| Flask | 3.1.3 |
| Werkzeug | 3.1.9 |
| Jinja2 | 3.1.6 |
| Flask-Admin | 2.2.1 |
| Flask-Security-Too | 5.9.3 |
| Flask-WTF / WTForms | 1.3.0 / 3.3.2 |
| Flask-SQLAlchemy / SQLAlchemy | 3.1.1 / 2.1.9 |
| Flask-Migrate / Alembic | 4.1.0 / 1.20.1 |
| Bootstrap in the application templates | 5.3.2 |

Flask-Admin uses its Bootstrap 4 theme; this is separate from the Bootstrap 5
application UI. Check `requirements.txt` and the relevant templates/workflows
for current pins before changing or documenting versions.

## Tests and validation

The detailed test and database instructions are in
[`tests/README.md`](tests/README.md). In brief:

1. Activate the Conda environment and ensure MySQL is running and accessible:

   ```bash
   conda activate ogre314
   ```

2. Install the project requirements and Chromium if needed, then run the
   browser and Flask test-client suite:

   ```bash
   python -m pip install -r requirements.txt
   python -m playwright install --with-deps chromium
   pytest tests/ -v
   ```

   The suite needs MySQL 8-compatible access. Set `MYSQL_HOST`, `MYSQL_PORT`,
   `MYSQL_USER`, and `MYSQL_PASSWORD` when the local connection differs from
   the defaults documented in `tests/README.md`. Tests create a uniquely named
   test database and clean it up; do not point test runs at a production
   database.

3. For API-only changes, run the focused API tests:

   ```bash
   pytest tests/test_api.py -v
   ```

   These still require the test MySQL database.

4. For OpenAPI schema consistency changes, run:

   ```bash
   python tests/check-schema.py
   ```

   This is also run by the separate Schema CI workflow. The Playwright workflow
   runs `pytest tests/ -v` against MySQL 8 and retains browser diagnostics on
   failure.

For changes to generated database models, follow the schema workflow below,
then create and apply a migration for a deployed database:

```bash
flask db migrate -m "Describe the schema change"
flask db upgrade
```

Review the generated migration before applying it. Do not treat
`db.create_all()` in the test fixtures as a replacement for production
migrations.

## Templates and design system

Read [`DESIGN_SYSTEM.md`](DESIGN_SYSTEM.md) before making broad UI or styling
changes. The application uses Bootstrap 5.3.2, with shared design tokens and
base styles in `templates/bootstrap5_base.html` and
`static/css/ogrdb-design-system.css`. Reuse the existing CSS custom properties,
utility classes, and component patterns rather than duplicating styles.

Templates use Jinja2 and commonly extend shared base templates. Preserve their
blocks and inheritance structure. Prefer accessible, user-facing labels and
controls, maintain responsive layouts, and keep keyboard focus states visible.
The `/design-system-demo` page is available for viewing the system's component
examples.

## Schema-driven models, forms, and templates

Many database model, form, table, and template files are generated from YAML.
The primary source schema is
[`schema/inferred_gene_submission_schema.yaml`](schema/inferred_gene_submission_schema.yaml);
the generator and its output mapping are in
[`schema/build_from_schema.py`](schema/build_from_schema.py). See also
[`schema/README_schema.txt`](schema/README_schema.txt).

Schema properties control both data and presentation. For example, `type`
selects generated model/form field behavior; `label` and `description` provide
UI text and help; and flags such as `readonly`, `tableview`, `hide`, and
`private` affect generated views and forms. The generator also interprets
relationship, validation, and layout properties. Inspect nearby schema entries
and generated output before adding or changing a property.

Generated files identify themselves in their headers. Change the YAML source
instead of editing generated code by hand, then regenerate and review every
affected file. The generator writes paths relative to the current working
directory, so run it from the repository root. Its current command-line parser
requires two positional paths, but only loads the first; loading/merging the
second markup file is currently commented out. Until that interface is fixed,
the following invokes it with the same schema path in both positions:

```bash
python schema/build_from_schema.py schema/inferred_gene_submission_schema.yaml schema/inferred_gene_submission_schema.yaml
```

The generator imports `yamlordereddictloader`; make sure it is available in the
active environment before running the script. Review `git diff` after
regeneration, since the script writes generated files directly. Preserve
project-specific customizations in the existing handwritten helpers or
`_*.py` mixin files where the generator supports them, rather than in generated
files.

After generation:

1. Review the model, form, table, and template diffs for unintended changes.
2. Run the focused tests and schema checks affected by the change.
3. Generate and review an Alembic migration if the database schema changed.
4. Update test fixtures and expected API output when the data shape or behavior
   changed.

## Configuration and sensitive files

Local configuration is split between `config.cfg` and `secret.cfg`. Keep
credentials and API keys out of source control; use the local secret
configuration expected by the app and the test-specific configuration created
by the test fixtures. Never copy production secrets into tests or examples.

## Pull request expectations

- Keep the change scoped to the requested behavior.
- Include or update focused tests for changed behavior.
- Update directly related documentation when commands, workflows, or supported
  behavior change.
- Report the checks run and any environmental limitation that prevented a
  check from running.
