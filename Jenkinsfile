pipeline {
    agent any

    environment {
        IMAGE_BACKEND  = "asap-backend"
        IMAGE_MAPUI    = "asap-mapui"
        IMAGE_DRIVERUI = "asap-driverui"
        REGISTRY       = "${env.DOCKER_REGISTRY ?: 'localhost'}"
        BUILD_TAG      = "${env.BUILD_NUMBER ?: 'latest'}"
    }

    options {
        timeout(time: 30, unit: 'MINUTES')
        disableConcurrentBuilds()
    }

    stages {

        // ── 1. Checkout ──────────────────────────────────────────────────
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        // ── 2. Backend: lint + unit tests ────────────────────────────────
        stage('Backend — Test') {
            agent {
                docker {
                    image 'python:3.11-slim'
                    args  '--user root'
                    reuseNode true
                }
            }
            steps {
                dir('backend') {
                    sh '''
                        pip install --quiet --no-cache-dir -r requirements.txt pytest pytest-asyncio
                        python -m pytest tests/ -v --tb=short
                    '''
                }
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'backend/test-results/*.xml'
                }
            }
        }

        // ── 3. Build Docker images ────────────────────────────────────────
        stage('Build Images') {
            parallel {
                stage('Build backend') {
                    steps {
                        sh "docker build -t ${IMAGE_BACKEND}:${BUILD_TAG} ./backend"
                    }
                }
                stage('Build mapUI') {
                    steps {
                        sh "docker build -t ${IMAGE_MAPUI}:${BUILD_TAG} ./frontend/mapUI"
                    }
                }
                stage('Build driverUI') {
                    steps {
                        sh "docker build -t ${IMAGE_DRIVERUI}:${BUILD_TAG} ./frontend/driverUI"
                    }
                }
            }
        }

        // ── 4. Integration smoke-test (docker-compose) ────────────────────
        stage('Integration Smoke-test') {
            when {
                anyOf {
                    branch 'main'
                    branch 'asap_dev'
                }
            }
            steps {
                // Requires MONGODB_URI injected from Jenkins credentials
                withCredentials([string(credentialsId: 'MONGODB_URI', variable: 'MONGODB_URI'),
                                 string(credentialsId: 'DB_NAME',     variable: 'DB_NAME')]) {
                    sh '''
                        # Write env file consumed by docker-compose
                        printf "MONGODB_URI=%s\nDB_NAME=%s\nCOLLECTION_NAME=parkingLotCollection\n" \
                               "$MONGODB_URI" "$DB_NAME" > backend/.env

                        docker compose up -d --build
                        sleep 10

                        # Health-check: backend must return 200
                        curl --fail --retry 5 --retry-delay 3 http://localhost:8000/

                        docker compose down -v
                    '''
                }
            }
            post {
                failure {
                    sh 'docker compose down -v || true'
                }
                always {
                    sh 'rm -f backend/.env'
                }
            }
        }

        // ── 5. Push images to registry (main branch only) ─────────────────
        stage('Push Images') {
            when { branch 'main' }
            steps {
                withCredentials([usernamePassword(
                        credentialsId: 'DOCKER_REGISTRY_CREDS',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_PASS')]) {
                    sh '''
                        echo "$DOCKER_PASS" | docker login "$REGISTRY" -u "$DOCKER_USER" --password-stdin

                        docker tag ${IMAGE_BACKEND}:${BUILD_TAG}  ${REGISTRY}/${IMAGE_BACKEND}:${BUILD_TAG}
                        docker tag ${IMAGE_MAPUI}:${BUILD_TAG}    ${REGISTRY}/${IMAGE_MAPUI}:${BUILD_TAG}
                        docker tag ${IMAGE_DRIVERUI}:${BUILD_TAG} ${REGISTRY}/${IMAGE_DRIVERUI}:${BUILD_TAG}

                        docker push ${REGISTRY}/${IMAGE_BACKEND}:${BUILD_TAG}
                        docker push ${REGISTRY}/${IMAGE_MAPUI}:${BUILD_TAG}
                        docker push ${REGISTRY}/${IMAGE_DRIVERUI}:${BUILD_TAG}

                        # Also tag/push :latest
                        for img in ${IMAGE_BACKEND} ${IMAGE_MAPUI} ${IMAGE_DRIVERUI}; do
                            docker tag  ${img}:${BUILD_TAG} ${REGISTRY}/${img}:latest
                            docker push ${REGISTRY}/${img}:latest
                        done

                        docker logout "$REGISTRY"
                    '''
                }
            }
        }

        // ── 6. Deploy to staging (main branch only) ───────────────────────
        stage('Deploy — Staging') {
            when { branch 'main' }
            steps {
                echo "Deploy step: update your remote server or Kubernetes manifests here."
                // Example with SSH:
                // sshagent(['DEPLOY_SSH_KEY']) {
                //     sh '''
                //         ssh user@staging-host "
                //             cd /opt/asap &&
                //             docker compose pull &&
                //             docker compose up -d
                //         "
                //     '''
                // }
            }
        }
    }

    post {
        success {
            echo "Pipeline succeeded — build #${BUILD_NUMBER} is ready."
        }
        failure {
            echo "Pipeline failed — check the logs above."
        }
        cleanup {
            // Remove dangling images created during this build
            sh 'docker image prune -f || true'
        }
    }
}
