.PHONY: test lint up down dry-run apply

test:
	python3 -m unittest discover -s tests -v

lint:
	python3 -m py_compile scripts/twenty_client.py scripts/add_fields.py scripts/create_views.py
	python3 -c "import json; json.load(open('workflows/lead_intake.n8n.json'))"; python3 -c "import json; json.load(open('workflows/enquiry-to-twenty.json'))"
	docker compose config -q

up:
	docker compose up -d

down:
	docker compose down

dry-run:
	python3 scripts/add_fields.py
	python3 scripts/create_views.py

apply:
	python3 scripts/add_fields.py --apply
	python3 scripts/create_views.py --apply
