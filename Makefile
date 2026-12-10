.DEFAULT_GOAL := all

QUALITY ?= final

ifneq ($(shell command -v brew 2>/dev/null),)
BREW_PREFIX := $(shell brew --prefix)
export PKG_CONFIG_PATH := $(BREW_PREFIX)/lib/pkgconfig:$(BREW_PREFIX)/share/pkgconfig$(if $(PKG_CONFIG_PATH),:$(PKG_CONFIG_PATH))
endif

.PHONY: all deps capture video verify check preview sample

all: verify

deps:
	uv sync --locked --group dev

check: deps
	uv run --locked ruff check video
	uv run --locked ruff format --check video
	uv run --locked pytest

capture: deps
	@for tool in curl ffprobe; do \
		command -v "$$tool" >/dev/null || { echo "Missing required tool: $$tool" >&2; exit 1; }; \
	done
	@if [ ! -s build/video/capture/demo.json ] || [ ! -s build/video/capture/boot.log ]; then \
		for tool in qemu-system-x86_64 butane ssh ssh-keygen; do \
			command -v "$$tool" >/dev/null || { echo "Missing capture tool: $$tool" >&2; exit 1; }; \
		done; \
		test -r /dev/kvm && test -w /dev/kvm || { echo "Capture requires read/write access to /dev/kvm." >&2; exit 1; }; \
		uv run --locked python -m video.capture; \
	fi

video: check capture
	uv run --locked python -m video.build --quality $(QUALITY)

verify: video
	uv run --locked python -m video.verify --quality $(QUALITY)

preview:
	$(MAKE) QUALITY=preview all

sample: check
	uv run --locked python -m video.build --sample --quality preview
	uv run --locked python -m video.verify --sample --quality preview
