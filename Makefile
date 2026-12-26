.PHONY: init test verify status check

init:
	./init.sh

test:
	python3 -m unittest discover -s tests

verify:
	./verify.sh

status:
	python3 status.py

check:
	python3 scripts/integration_check.py

eval:
	python3 scripts/eval_golden.py
