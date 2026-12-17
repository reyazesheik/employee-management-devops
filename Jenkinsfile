
pipeline {
    agent any

    options {
        timestamps()
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Checking out Employee Management project'
                checkout scm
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
                echo 'Installing Python dependencies'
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
                echo 'Running Pytest automated tests'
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
                      -t employee-management-app:${BUILD_NUMBER} \
                      -f devops/docker/Dockerfile .
                '''
            }
        }

        stage('Pipeline Success') {
            steps {
	                echo 'Employee Management CI pipeline completed!'
            }
        }
    }

    post {
        success {
            echo 'BUILD SUCCESSFUL'
        }
        failure {
            echo 'BUILD FAILED - Check console output'
        }
    }
}

