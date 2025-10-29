

rvm:
  ./bin/utils/restore_vm.sh

check:
  ansible-playbook local.yml --check


role name:
    mkdir -p roles/{{name}}/defaults
    mkdir -p roles/{{name}}/files
    mkdir -p roles/{{name}}/handlers
    mkdir -p roles/{{name}}/tasks
    mkdir -p roles/{{name}}/vars
    touch roles/{{name}}/tasks/main.yml
    touch roles/{{name}}/vars/main.yml

build:
  docker build -t debian-test .

up:
  # docker compose up --build
  docker compose up --rm

gui:
  bootstrap.sh --tags gui