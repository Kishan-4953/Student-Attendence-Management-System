def run(cmd) { if (isUnix()) { sh cmd } else { bat cmd } }

pipeline {
  agent any
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Build')    { steps { script { run 'docker compose build' } } }
    stage('Test')     { steps { script { run 'docker compose run --rm --no-deps web python -m unittest -v' } } }
    stage('Deploy')   { steps { script { run 'docker compose up -d' } } }
  }
}
