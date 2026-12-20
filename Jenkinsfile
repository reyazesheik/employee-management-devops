pipeline {
    agent any

    options {
        timestamps()
    }

    environment {
        IMAGE_NAME = 'employee-management-app'
        DOCKERHUB_REPO = 'reyazesheik/employee-management'
        DB_NAME = 'employee_db'
        DB_PORT = '5432'
        COMPOSE_PROJECT_NAME = 'employee-management'
        AWS_DEFAULT_REGION = 'ap-south-1'
        EC2_HOST = '3.110.208.107'
        K8S_NAMESPACE = 'employee-management'
        K8S_DEPLOYMENT = 'employee-app'
        K8S_CONTAINER = 'employee-app'
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Checking out Employee Management project'
                checkout scm
            }
        }

        stage('AWS Authentication Test') {
            steps {
                withCredentials([
                    file(
                        credentialsId: 'aws-credentials-file',
                        variable: 'AWS_CREDENTIALS'
                    )
                ]) {
                    sh '''
                        set +x
                        export AWS_SHARED_CREDENTIALS_FILE="$AWS_CREDENTIALS"
                        export AWS_DEFAULT_REGION="ap-south-1"

                        echo "Checking AWS authentication..."
                        aws sts get-caller-identity
                    '''
                }
            }
        }

        stage('Terraform Init') {
            steps {
                withCredentials([
                    file(
                        credentialsId: 'aws-credentials-file',
                        variable: 'AWS_CREDENTIALS'
                    )
                ]) {
                    dir('terraform') {
                        sh '''
                            set +x
                            export AWS_SHARED_CREDENTIALS_FILE="$AWS_CREDENTIALS"
                            export AWS_DEFAULT_REGION="ap-south-1"

                            terraform init -input=false
                        '''
                    }
                }
            }
        }

        stage('Terraform Validate') {
            steps {
                dir('terraform') {
                    sh 'terraform validate'
                }
            }
        }

        stage('Terraform Plan') {
            steps {
                withCredentials([
                    file(
                        credentialsId: 'aws-credentials-file',
                        variable: 'AWS_CREDENTIALS'
                    )
                ]) {
                    dir('terraform') {
                        sh '''
                            set +x
                            export AWS_SHARED_CREDENTIALS_FILE="$AWS_CREDENTIALS"
                            export AWS_DEFAULT_REGION="ap-south-1"

                            terraform plan -input=false -no-color
                        '''
                    }
                }
            }
        }

        stage('Verify Project Structure') {
            steps {
                sh '''
                    test -f application/wsgi.py
                    test -f application/requirements.txt
                    test -f application/tests/test_app.py
                    test -f devops/docker/Dockerfile
                    test -f docker-compose.yml
                    echo "All required files found!"
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 --version
                    python3 -m venv .venv-ci
                    . .venv-ci/bin/activate
                    python -m pip install --upgrade pip
                    pip install -r application/requirements.txt
                '''
            }
        }

        stage('Automated Testing') {
            steps {
                sh '''
                    . .venv-ci/bin/activate
                    python -m pytest application/tests -v
                '''
            }
        }

        stage('Docker Build') {
            steps {
                echo 'Building Employee Management Docker image'

                sh '''
                    docker build \
                      -t ${IMAGE_NAME}:${BUILD_NUMBER} \
                      -f devops/docker/Dockerfile .
                '''
            }
        }

        stage('Docker Hub Push') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKERHUB_USER',
                        passwordVariable: 'DOCKERHUB_TOKEN'
                    )
                ]) {
                    sh '''
                        set +x
                        trap 'docker logout >/dev/null 2>&1 || true' EXIT

                        echo "$DOCKERHUB_TOKEN" | docker login \
                            -u "$DOCKERHUB_USER" --password-stdin

                        docker tag ${IMAGE_NAME}:${BUILD_NUMBER} \
                            ${DOCKERHUB_REPO}:${BUILD_NUMBER}

                        docker push ${DOCKERHUB_REPO}:${BUILD_NUMBER}
                    '''
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                sh '''
                    set -eu

                    echo "Checking Kubernetes connectivity..."
                    kubectl -n ${K8S_NAMESPACE} get deployment ${K8S_DEPLOYMENT}

                    echo "Deploying image ${DOCKERHUB_REPO}:${BUILD_NUMBER}"

                    kubectl -n ${K8S_NAMESPACE} set image \
                        deployment/${K8S_DEPLOYMENT} \
                        ${K8S_CONTAINER}=${DOCKERHUB_REPO}:${BUILD_NUMBER}

                    echo "Waiting for Kubernetes rollout..."

                    kubectl -n ${K8S_NAMESPACE} rollout status \
                        deployment/${K8S_DEPLOYMENT} \
                        --timeout=180s

                    echo "Kubernetes deployment status:"
                    kubectl -n ${K8S_NAMESPACE} get deployment ${K8S_DEPLOYMENT}

                    kubectl -n ${K8S_NAMESPACE} get pods -l app=employee-app
                '''
            }
        }

        stage('Deploy with Docker Compose') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'employee-db-credentials',
                        usernameVariable: 'DB_USER',
                        passwordVariable: 'DB_PASSWORD'
                    )
                ]) {
                    withEnv(["IMAGE_TAG=${BUILD_NUMBER}"]) {
                        sh '''
                            docker-compose -p ${COMPOSE_PROJECT_NAME} config --quiet

                            docker-compose -p ${COMPOSE_PROJECT_NAME} \
                              up -d --no-build app
                        '''
                    }
                }
            }
        }

        stage('Health Check') {
            steps {
                sh '''
                    sleep 5

                    docker exec employee-app python -c \
                    "import urllib.request; print(urllib.request.urlopen('http://localhost:5000/health').read().decode())"
                '''
            }
        }

        stage('Ansible Configuration') {
            steps {
                sshagent(credentials: ['ec2-ssh-key']) {
                    withCredentials([
                        string(
                            credentialsId: 'ansible-vault-password',
                            variable: 'ANSIBLE_VAULT_PASSWORD'
                        )
                    ]) {
                        sh '''
                            set +x
                            set -eu

                            VAULT_PASSWORD_FILE=$(mktemp)
                            trap 'rm -f "$VAULT_PASSWORD_FILE"' EXIT

                            chmod 600 "$VAULT_PASSWORD_FILE"
                            printf '%s' "$ANSIBLE_VAULT_PASSWORD" \
                                > "$VAULT_PASSWORD_FILE"

                            unset ANSIBLE_VAULT_PASSWORD

                            export ANSIBLE_SSH_COMMON_ARGS="-o StrictHostKeyChecking=accept-new"

                            echo "Running Ansible configuration on EC2..."

                            ansible-playbook \
                                -i ansible/inventory.ini \
                                ansible/site.yml \
                                --vault-password-file "$VAULT_PASSWORD_FILE"

                            echo "Ansible configuration completed successfully!"
                        '''
                    }
                }
            }
        }

        stage('Deploy to AWS EC2') {
            steps {
                sshagent(credentials: ['ec2-ssh-key']) {
                    sh '''
                        ssh -o StrictHostKeyChecking=accept-new \
                            ubuntu@${EC2_HOST} \
                            "cd ~/employee-management-devops && \
                            docker pull ${DOCKERHUB_REPO}:${BUILD_NUMBER} && \
                            docker tag ${DOCKERHUB_REPO}:${BUILD_NUMBER} ${IMAGE_NAME}:${BUILD_NUMBER} && \
                            IMAGE_TAG=${BUILD_NUMBER} docker compose up -d --no-build app && \
                            sleep 5 && \
                            curl -fsS http://localhost:5000/health"
                    '''
                }
            }
        }

        stage('Pipeline Success') {
            steps {
                echo 'Employee Management CI/CD pipeline completed!'
            }
        }
    }

    post {
        success {
            echo 'BUILD SUCCESSFUL - Application deployed to Kubernetes, local Docker and AWS EC2!'
        }

        failure {
            echo 'BUILD FAILED - Check Jenkins console output'
        }
    }
}
