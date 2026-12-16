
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
                echo 'Verifying project files'

                sh '''
                    pwd
                    ls -la

                    test -f application/wsgi.py
                    test -f application/requirements.txt
                    test -f application/tests/test_app.py
                    test -f devops/docker/Dockerfile
                    test -f docker-compose.yml

                    echo "All required project files found!"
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
