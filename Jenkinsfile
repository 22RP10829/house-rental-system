pipeline {
    agent any

    environment {
        BACKEND_IMAGE = 'africanbeast/house-rental-backend:1.0'
        FRONTEND_IMAGE = 'africanbeast/house-rental-frontend:1.0'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Docker Images') {
            steps {
                sh '''
                    docker build -t $BACKEND_IMAGE ./backend
                    docker build -t $FRONTEND_IMAGE ./frontend
                '''
            }
        }

        stage('Login and Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-credentials',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_TOKEN'
                )]) {
                    sh '''
                        echo "$DOCKER_TOKEN" | docker login \
                            -u "$DOCKER_USER" --password-stdin

                        docker push $BACKEND_IMAGE
                        docker push $FRONTEND_IMAGE
                    '''
                }
            }
        }

        stage('Deploy Application') {
            steps {
                sh '''
                    docker compose -f compose.hub.yaml pull
                    docker compose -f compose.hub.yaml up -d
                '''
            }
        }

        stage('Test Application') {
            steps {
                sh '''
                    for i in $(seq 1 10); do
                        if curl -fsS http://localhost:8080 > /dev/null; then
                            echo "House Rental System is responding successfully!"
                            exit 0
                        fi
                        sleep 3
                    done

                    echo "Application test failed."
                    exit 1
                '''
            }
        }
    }

    post {
        always {
            sh 'docker logout || true'
        }
    }
}
