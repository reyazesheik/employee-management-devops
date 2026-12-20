
FROM jenkins/jenkins:lts-jdk21

USER root

ARG TERRAFORM_VERSION=1.17.3
ARG TERRAFORM_SHA256=c020da3e2b9e6ab1484119034bfe4233aa2b1669fc10e2455edded020ccd0510
ARG KUBECTL_VERSION=v1.36.1

RUN apt-get update \
    && apt-get install -y docker.io python3 python3-venv python3-pip curl unzip \
    && python3 -m venv /opt/ansible-venv \
    && /opt/ansible-venv/bin/pip install --no-cache-dir ansible-core \
    && ln -s /opt/ansible-venv/bin/ansible /usr/local/bin/ansible \
    && ln -s /opt/ansible-venv/bin/ansible-playbook /usr/local/bin/ansible-playbook \
    && ln -s /opt/ansible-venv/bin/ansible-vault /usr/local/bin/ansible-vault \
    && curl -fsSLo /tmp/terraform.zip \
       https://releases.hashicorp.com/terraform/${TERRAFORM_VERSION}/terraform_${TERRAFORM_VERSION}_linux_amd64.zip \
    && echo "${TERRAFORM_SHA256}  /tmp/terraform.zip" | sha256sum -c - \
    && unzip /tmp/terraform.zip -d /usr/local/bin/ \
    && rm -f /tmp/terraform.zip \
    && curl -fsSLo /tmp/awscliv2.zip \
       https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip \
    && unzip -q /tmp/awscliv2.zip -d /tmp \
    && /tmp/aws/install \
    && rm -rf /tmp/aws /tmp/awscliv2.zip \
    && curl -SL https://github.com/docker/compose/releases/download/v2.40.3/docker-compose-linux-x86_64 \
       -o /usr/local/bin/docker-compose \
    && chmod +x /usr/local/bin/docker-compose \
    && curl -fsSLo /usr/local/bin/kubectl \
       https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl \
    && curl -fsSLo /tmp/kubectl.sha256 \
       https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl.sha256 \
    && echo "$(cat /tmp/kubectl.sha256)  /usr/local/bin/kubectl" | sha256sum --check - \
    && chmod 0755 /usr/local/bin/kubectl \
    && rm -f /tmp/kubectl.sha256 \
    && rm -rf /var/lib/apt/lists/*

USER jenkins
