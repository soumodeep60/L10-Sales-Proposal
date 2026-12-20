@description('Azure region')
param location string = resourceGroup().location

@description('Container image')
param agentImage string

@description('Azure Foundry endpoint')
@secure()
param foundryEndpoint string

@description('Azure Foundry deployment name')
param foundryDeployment string

resource logAnalytics 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: 'l10-law'
  location: location
  properties: { retentionInDays: 30 }
}

resource environment 'Microsoft.App/managedEnvironments@2024-03-01' = {
  name: 'l10-aca-env'
  location: location
  properties: {
    appLogsConfiguration: {
      destination: 'log-analytics'
      logAnalyticsConfiguration: {
        customerId: logAnalytics.properties.customerId
        sharedKey: logAnalytics.listKeys().primarySharedKey
      }
    }
  }
}

resource agent 'Microsoft.App/containerApps@2024-03-01' = {
  name: 'l10-sales-agent'
  location: location
  identity: { type: 'SystemAssigned' }
  properties: {
    managedEnvironmentId: environment.id
    configuration: {
      ingress: { external: true, targetPort: 8001 }
    }
    template: {
      containers: [{
        name: 'agent'
        image: agentImage
        env: [
          { name: 'MODE', value: 'live' }
          { name: 'PROJECT', value: 'sales-proposal' }
          { name: 'AZURE_FOUNDRY_ENDPOINT', value: foundryEndpoint }
          { name: 'LLM_MODEL', value: foundryDeployment }
        ]
        resources: { cpu: json('0.5'), memory: '1Gi' }
      }]
      scale: { minReplicas: 1, maxReplicas: 3 }
    }
  }
}
