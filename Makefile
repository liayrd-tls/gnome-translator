# Makefile for GNOME Translator

.PHONY: help install uninstall run clean deb

help:
	@echo "GNOME Translator - Makefile"
	@echo ""
	@echo "Available targets:"
	@echo "  make install    - Install to ~/.local/share/gnome-translator"
	@echo "  make uninstall  - Remove installation"
	@echo "  make run        - Run without installing"
	@echo "  make clean      - Clean build artifacts"
	@echo "  make deb        - Build .deb package (requires dpkg-deb)"
	@echo ""

install:
	@bash install.sh

uninstall:
	@bash uninstall.sh

run:
	@./run.sh

clean:
	@echo "Cleaning build artifacts..."
	@rm -rf venv build dist *.egg-info
	@find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete
	@echo "✓ Cleaned"

deb:
	@bash build-deb.sh
