.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara830 demo

grafico:
	./bin/ara830 grafico assets/grafico.svg

serve:
	./bin/ara830 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara830 grafico /tmp/grafico-830.svg
	diff assets/grafico.svg /tmp/grafico-830.svg

clean:
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
