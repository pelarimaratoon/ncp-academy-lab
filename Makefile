.DEFAULT_GOAL := help
export PATH := $(HOME)/.docker/bin:/Applications/Docker.app/Contents/Resources/bin:$(PATH)
P ?= 05
N ?= leaf1

help: ## show this help
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-12s %s\n", $$1, $$2}'

preflight: ## check Docker, CPU, memory and kernel features
	@./scripts/preflight.sh

build: ## build the switch / host / ibsim images
	docker build -q --target switch -t ncp-lab/switch:latest images/cumulus-lite
	docker build -q --target host   -t ncp-lab/host:latest   images/cumulus-lite
	docker build -q -t ncp-lab/ibsim:latest images/ibsim

test: ## unit tests: nv-lite, course content, UI server, markdown renderer (no Docker needed)
	python3 -m unittest discover -s tests -v
	@if command -v node >/dev/null 2>&1; then node tests/md_test.mjs; else echo "node not found: skipped tests/md_test.mjs (markdown renderer)"; fi

content: ## validate the Academy course content (units, quizzes, glossary, commands, use-case coverage)
	@python3 academy/loader.py

up: ## deploy the bootcamp topology (2 leaf, 2 spine, 4 hosts)
	@./scripts/lab.sh up
down: ## destroy the bootcamp topology
	@./scripts/lab.sh down
status: ## list running lab containers
	@./scripts/lab.sh status
solve: ## apply the solution of practice P (e.g. make solve P=05)
	@./scripts/lab.sh solve $(P)
reset: ## factory state: empty switch configs, clean hosts
	@./scripts/lab.sh reset
verify: ## check practice P (waits for convergence), e.g. make verify P=05
	@python3 validation/verify.py $(P)
shell: ## bash on node N (make shell N=leaf1)
	@./scripts/lab.sh shell $(N)
vtysh: ## FRR shell on node N
	@./scripts/lab.sh vtysh $(N)

ui: ## open NCP Academy (course, practice, live lab) at http://127.0.0.1:8088
	@python3 ui/server.py

uc: ## AI use cases: make uc UC=1 A=up   (UC 1-4, see labs/uc*/README.md)
	@./scripts/uc.sh $(UC) $(A)

curriculum: ## verify study use cases: make curriculum ID=54 (ID=all runs every RUN/CALC one); see labs/curriculum/README.md
	@python3 curriculum/engine.py run $(or $(ID),all)
curriculum-docs: ## regenerate labs/curriculum/*.md from curriculum/level*.py
	@python3 curriculum/engine.py gen

rdma-up: ## (experimental) Soft-RoCE lab: 2 hosts + 1 switch, see labs/rdma/README.md
	@./scripts/rdma.sh up
rdma-test: ## (experimental) ib_write_bw / ib_write_lat between the RDMA hosts
	@./scripts/rdma.sh test
rdma-down: ## destroy the RDMA lab
	@./scripts/rdma.sh down

ib-up: ## start the simulated InfiniBand fabric (ibsim + OpenSM)
	@docker rm -f ncp-ibsim >/dev/null 2>&1; docker run -d --name ncp-ibsim ncp-lab/ibsim:latest >/dev/null && echo "ibsim started - try: make ib-shell"
ib-down: ## stop the InfiniBand simulator
	@docker rm -f ncp-ibsim
ib-shell: ## shell on a simulated DGX HCA (make ib-shell NODE="dgx02 mlx5_1")
	@docker exec -it ncp-ibsim ibhost "$(or $(NODE),dgx01 mlx5_0)"

.PHONY: content curriculum curriculum-docs uc ui rdma-up rdma-test rdma-down help preflight build test up down status solve reset verify shell vtysh ib-up ib-down ib-shell
