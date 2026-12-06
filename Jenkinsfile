pipeline {
    agent any

    environment {
        PATH = "/Users/princevaviya/.local/bin:/opt/homebrew/bin:/Users/princevaviya/.nvm/versions/node/v22.23.1/bin:/usr/local/bin:/usr/bin:/bin"
        STREAMLIT_PORT = "8501"
        API_PORT = "8000"
        REPORTS_DIR = "${WORKSPACE}/reports"
    }

    stages {
        stage('Clean & Prepare Reports') {
            steps {
                sh '''
                    rm -rf "${REPORTS_DIR}"
                    mkdir -p "${REPORTS_DIR}/screenshots" "${REPORTS_DIR}/jmeter_report"
                '''
            }
        }

        stage('Install Python & Node Dependencies') {
            steps {
                sh '''
                    uv sync
                    npm ci || npm install
                '''
            }
        }

        stage('Python Pytest Suite (19 Locked Cases)') {
            steps {
                sh '''
                    uv run pytest -v --junitxml="${REPORTS_DIR}/pytest_results.xml"
                '''
            }
        }

        stage('Start Python App & API Servers') {
            steps {
                sh '''
                    uv run streamlit run app.py --server.port ${STREAMLIT_PORT} --server.headless true > "${REPORTS_DIR}/streamlit.log" 2>&1 &
                    echo $! > "${REPORTS_DIR}/streamlit.pid"

                    uv run uvicorn api:app --host 127.0.0.1 --port ${API_PORT} > "${REPORTS_DIR}/fastapi.log" 2>&1 &
                    echo $! > "${REPORTS_DIR}/fastapi.pid"

                    for i in $(seq 1 30); do
                        if curl -sf "http://127.0.0.1:${STREAMLIT_PORT}/_stcore/health" >/dev/null && \
                           curl -sf "http://127.0.0.1:${API_PORT}/health" >/dev/null; then
                            echo "Both Streamlit and FastAPI servers are ready."
                            exit 0
                        fi
                        sleep 2
                    done
                    echo "Servers failed to start in time."
                    exit 1
                '''
            }
        }

        stage('Selenium Edge POM (6 Scenarios + Extent Report)') {
            steps {
                dir('selenium-tests') {
                    sh '''
                        mvn test -Dapp.url="http://localhost:${STREAMLIT_PORT}" \
                                 -Dheadless=true \
                                 -Dreports.dir="${REPORTS_DIR}"
                    '''
                }
            }
        }

        stage('Cypress E2E (1 Scenario)') {
            steps {
                sh '''
                    env -u ELECTRON_RUN_AS_NODE npx cypress run --browser edge --headless --config baseUrl=http://localhost:${STREAMLIT_PORT}
                '''
            }
        }

        stage('JMeter Load Test (3 Scenarios)') {
            steps {
                sh '''
                    jmeter -n -t jmeter/translator_load_test.jmx \
                           -Jhost=127.0.0.1 -Jport=${API_PORT} \
                           -l "${REPORTS_DIR}/jmeter_results.jtl" \
                           -e -o "${REPORTS_DIR}/jmeter_report"
                '''
            }
        }
    }

    post {
        always {
            sh '''
                if [ -f "${REPORTS_DIR}/streamlit.pid" ]; then kill $(cat "${REPORTS_DIR}/streamlit.pid") 2>/dev/null || true; fi
                if [ -f "${REPORTS_DIR}/fastapi.pid" ]; then kill $(cat "${REPORTS_DIR}/fastapi.pid") 2>/dev/null || true; fi
            '''
            junit allowEmptyResults: true, testResults: 'reports/pytest_results.xml,selenium-tests/target/surefire-reports/TEST-*.xml'
            archiveArtifacts artifacts: 'reports/**,docs/**', allowEmptyArchive: true
        }
    }
}

