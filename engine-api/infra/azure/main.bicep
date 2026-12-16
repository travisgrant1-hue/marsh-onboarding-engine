// Group Onboarding Engine API - Azure deployment (Australia East)
//
// Deploys: Log Analytics workspace, user-assigned managed identity, Key Vault (RBAC) holding the
// MPOWER client secret and the database connection string, Azure Database for PostgreSQL Flexible
// Server, a Container Apps environment, the API container app, and (optionally) a scheduled
// Container Apps Job that runs the MPOWER sync every 15 minutes.
//
// Deploy (see docs/ARCHITECTURE.md, "Deploying to Azure"):
//   az group create -n rg-onboarding-engine -l australiaeast
//   az deployment group create -g rg-onboarding-engine -f infra/azure/main.bicep \
//      -p infra/azure/main.parameters.json -p postgresAdminPassword=<from a secure store> \
//      -p mpowerClientSecret=<from a secure store>
//
// NOT VALIDATED against a live subscription from the build environment (no Azure access there):
// run `az bicep build -f infra/azure/main.bicep` and a what-if before the first deployment.
// Production hardening to agree with Marsh Cloud: private networking (VNet integration, private
// endpoints for Key Vault and PostgreSQL), Entra-only auth for PostgreSQL, and Marsh's landing-zone policies.

targetScope = 'resourceGroup'

@description('Azure region. Australia East keeps data onshore.')
param location string = 'australiaeast'

@description('Short name used in resource names, lower-case letters and digits.')
@maxLength(12)
param prefix string = 'onbengine'

@description('Container image, e.g. myregistry.azurecr.io/onboarding-engine-api:1.0.0')
param containerImage string

@description('Login server of the Azure Container Registry holding the image (the identity is granted AcrPull separately).')
param registryServer string

@description('Microsoft Entra tenant id (for inbound token validation and MPOWER).')
param tenantId string = subscription().tenantId

@description('Audience (Application ID URI) of the engine API app registration, e.g. api://onboarding-engine')
param entraAudience string

@description('Allowed browser origins (CORS), comma-separated. Leave empty when the UI is served by the API itself.')
param corsOrigins string = ''

@description('MPOWER org URL, e.g. https://yourorg.crm6.dynamics.com')
param mpowerOrgUrl string

@description('Client id of the Entra app registration used as the Dataverse application user.')
param mpowerClientId string

@secure()
@description('Client secret for the MPOWER app registration (prefer a certificate in production).')
param mpowerClientSecret string

@description('Write onboarding fields back to MPOWER opportunities.')
param mpowerWriteback bool = false

@description('Run the MPOWER sync as a scheduled Container Apps Job (recommended) instead of in-process.')
param useSyncJob bool = true

@description('Sync schedule for the job (cron, UTC). Default: every 15 minutes.')
param syncCron string = '*/15 * * * *'

param postgresAdminLogin string = 'onboardingadmin'

@secure()
param postgresAdminPassword string

@description('PostgreSQL SKU. Burstable B1ms is enough for the pilot.')
param postgresSkuName string = 'Standard_B1ms'

param tags object = {
  application: 'group-onboarding-engine'
  owner: 'Marsh Investments Wealth Distribution'
  dataClassification: 'Confidential'
}

var suffix = uniqueString(resourceGroup().id)
var kvName = take('kv-${prefix}-${suffix}', 24)
var pgName = 'pg-${prefix}-${suffix}'
var dbName = 'onboarding'
// Built-in role: Key Vault Secrets User
var kvSecretsUserRole = subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '4633458b-17de-408a-b874-0445c86b69e6')

resource logs 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: 'log-${prefix}-${suffix}'
  location: location
  tags: tags
  properties: {
    sku: { name: 'PerGB2018' }
    retentionInDays: 90
  }
}

resource identity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: 'id-${prefix}'
  location: location
  tags: tags
}

resource vault 'Microsoft.KeyVault/vaults@2023-07-01' = {
  name: kvName
  location: location
  tags: tags
  properties: {
    tenantId: tenantId
    sku: { family: 'A', name: 'standard' }
    enableRbacAuthorization: true
    enableSoftDelete: true
    enablePurgeProtection: true
    softDeleteRetentionInDays: 90
    publicNetworkAccess: 'Enabled' // restrict with private endpoints in production
  }
}

resource kvAccess 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(vault.id, identity.id, kvSecretsUserRole)
  scope: vault
  properties: {
    roleDefinitionId: kvSecretsUserRole
    principalId: identity.properties.principalId
    principalType: 'ServicePrincipal'
  }
}

resource postgres 'Microsoft.DBforPostgreSQL/flexibleServers@2022-12-01' = {
  name: pgName
  location: location
  tags: tags
  sku: { name: postgresSkuName, tier: 'Burstable' }
  properties: {
    version: '16'
    administratorLogin: postgresAdminLogin
    administratorLoginPassword: postgresAdminPassword
    storage: { storageSizeGB: 32 }
    backup: { backupRetentionDays: 14, geoRedundantBackup: 'Disabled' }
    highAvailability: { mode: 'Disabled' }
  }
}

resource database 'Microsoft.DBforPostgreSQL/flexibleServers/databases@2022-12-01' = {
  parent: postgres
  name: dbName
}

// Allows Azure services (incl. Container Apps) to reach the server. Replace with private access in production.
resource pgFirewall 'Microsoft.DBforPostgreSQL/flexibleServers/firewallRules@2022-12-01' = {
  parent: postgres
  name: 'AllowAzureServices'
  properties: { startIpAddress: '0.0.0.0', endIpAddress: '0.0.0.0' }
}

resource secretDb 'Microsoft.KeyVault/vaults/secrets@2023-07-01' = {
  parent: vault
  name: 'database-url'
  properties: {
    value: 'postgresql+psycopg://${postgresAdminLogin}:${uriComponent(postgresAdminPassword)}@${postgres.properties.fullyQualifiedDomainName}:5432/${dbName}?sslmode=require'
  }
}

resource secretMpower 'Microsoft.KeyVault/vaults/secrets@2023-07-01' = {
  parent: vault
  name: 'mpower-client-secret'
  properties: { value: mpowerClientSecret }
}

resource env 'Microsoft.App/managedEnvironments@2024-03-01' = {
  name: 'cae-${prefix}'
  location: location
  tags: tags
  properties: {
    appLogsConfiguration: {
      destination: 'log-analytics'
      logAnalyticsConfiguration: {
        customerId: logs.properties.customerId
        sharedKey: logs.listKeys().primarySharedKey
      }
    }
  }
}

var secrets = [
  { name: 'database-url', keyVaultUrl: secretDb.properties.secretUri, identity: identity.id }
  { name: 'mpower-client-secret', keyVaultUrl: secretMpower.properties.secretUri, identity: identity.id }
]

var commonEnv = [
  { name: 'APP_ENV', value: 'prod' }
  { name: 'APP_TIMEZONE', value: 'Australia/Brisbane' }
  { name: 'AUTH_MODE', value: 'entra' }
  { name: 'ENTRA_TENANT_ID', value: tenantId }
  { name: 'ENTRA_AUDIENCE', value: entraAudience }
  { name: 'CORS_ORIGINS', value: corsOrigins }
  { name: 'DATABASE_URL', secretRef: 'database-url' }
  { name: 'MOCK_MPOWER', value: 'false' }
  { name: 'MPOWER_ORG_URL', value: mpowerOrgUrl }
  { name: 'MPOWER_TENANT_ID', value: tenantId }
  { name: 'MPOWER_CLIENT_ID', value: mpowerClientId }
  { name: 'MPOWER_CLIENT_SECRET', secretRef: 'mpower-client-secret' }
  { name: 'MPOWER_WRITEBACK', value: string(mpowerWriteback) }
]

resource api 'Microsoft.App/containerApps@2024-03-01' = {
  name: 'ca-${prefix}-api'
  location: location
  tags: tags
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: { '${identity.id}': {} }
  }
  dependsOn: [ kvAccess, database, pgFirewall ]
  properties: {
    managedEnvironmentId: env.id
    configuration: {
      ingress: {
        external: true
        targetPort: 8000
        transport: 'auto'
        allowInsecure: false
      }
      registries: [ { server: registryServer, identity: identity.id } ]
      secrets: secrets
    }
    template: {
      containers: [
        {
          name: 'api'
          image: containerImage
          resources: { cpu: json('0.5'), memory: '1Gi' }
          env: concat(commonEnv, [
            { name: 'PUBLIC_BASE_URL', value: 'https://ca-${prefix}-api.${env.properties.defaultDomain}' }
            // In-process scheduler only when the job is not used (keep the app at one replica in that case).
            { name: 'SYNC_INTERVAL_MINUTES', value: useSyncJob ? '0' : '15' }
          ])
          probes: [
            { type: 'Liveness', httpGet: { path: '/health/live', port: 8000 }, periodSeconds: 30 }
            { type: 'Readiness', httpGet: { path: '/health/ready', port: 8000 }, periodSeconds: 15 }
          ]
        }
      ]
      scale: { minReplicas: 1, maxReplicas: useSyncJob ? 3 : 1 }
    }
  }
}

resource syncJob 'Microsoft.App/jobs@2024-03-01' = if (useSyncJob) {
  name: 'caj-${prefix}-sync'
  location: location
  tags: tags
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: { '${identity.id}': {} }
  }
  dependsOn: [ kvAccess, database ]
  properties: {
    environmentId: env.id
    configuration: {
      triggerType: 'Schedule'
      scheduleTriggerConfig: { cronExpression: syncCron, parallelism: 1, replicaCompletionCount: 1 }
      replicaTimeout: 900
      replicaRetryLimit: 0
      registries: [ { server: registryServer, identity: identity.id } ]
      secrets: secrets
    }
    template: {
      containers: [
        {
          name: 'mpower-sync'
          image: containerImage
          command: [ 'python', '-m', 'app.mpower.sync_job' ]
          resources: { cpu: json('0.25'), memory: '0.5Gi' }
          env: concat(commonEnv, [
            { name: 'PUBLIC_BASE_URL', value: 'https://ca-${prefix}-api.${env.properties.defaultDomain}' }
          ])
        }
      ]
    }
  }
}

output apiUrl string = 'https://${api.properties.configuration.ingress.fqdn}'
output keyVaultName string = vault.name
output managedIdentityPrincipalId string = identity.properties.principalId
output postgresHost string = postgres.properties.fullyQualifiedDomainName
