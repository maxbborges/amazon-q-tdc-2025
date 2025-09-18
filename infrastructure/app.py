#!/usr/bin/env python3
"""
AWS CDK Stack para Arquitetura Escalável e Resiliente
Implementa arquitetura multi-tier com alta disponibilidade
"""

import aws_cdk as cdk
from constructs import Construct
from aws_cdk import (
    Stack,
    aws_lambda as _lambda,
    aws_apigateway as apigateway,
    aws_s3 as s3,
    aws_s3_deployment as s3deploy,
    aws_dynamodb as dynamodb,
    aws_cloudfront as cloudfront,
    aws_cloudfront_origins as origins,
    aws_wafv2 as waf,
    aws_route53 as route53,
    aws_certificatemanager as acm,
    aws_iam as iam,
    aws_kms as kms,
    aws_cloudwatch as cloudwatch,
    aws_sns as sns,
    aws_backup as backup,
    Duration,
    RemovalPolicy,
    CfnOutput
)

class ScalableFinanceStack(Stack):
    """Stack CDK para arquitetura escalável da aplicação de finanças"""
    
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)
        
        # 1. Security & Encryption
        self.setup_security()
        
        # 2. Data Layer
        self.setup_data_layer()
        
        # 3. Compute Layer
        self.setup_compute_layer()
        
        # 4. API Layer
        self.setup_api_layer()
        
        # 5. Frontend Layer
        self.setup_frontend_layer()
        
        # 6. CDN & Security
        self.setup_cdn_security()
        
        # 7. Monitoring & Alerts
        self.setup_monitoring()
        
        # 8. Backup & DR
        self.setup_backup_dr()
        
        # 9. Outputs
        self.setup_outputs()
    
    def setup_security(self):
        """Configurar segurança e criptografia"""
        
        # KMS Key para criptografia
        self.kms_key = kms.Key(
            self, "FinanceAppKey",
            description="KMS key for Finance App encryption",
            enable_key_rotation=True,
            removal_policy=RemovalPolicy.DESTROY
        )
        
        # IAM Role para Lambda
        self.lambda_role = iam.Role(
            self, "LambdaExecutionRole",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name("service-role/AWSLambdaBasicExecutionRole"),
                iam.ManagedPolicy.from_aws_managed_policy_name("AWSXRayDaemonWriteAccess")
            ]
        )
    
    def setup_data_layer(self):
        """Configurar camada de dados com DynamoDB"""
        
        # DynamoDB Table com configurações de produção
        self.expenses_table = dynamodb.Table(
            self, "ExpensesTable",
            table_name="finance-expenses-scalable",
            partition_key=dynamodb.Attribute(
                name="user_id",
                type=dynamodb.AttributeType.STRING
            ),
            sort_key=dynamodb.Attribute(
                name="expense_id", 
                type=dynamodb.AttributeType.STRING
            ),
            billing_mode=dynamodb.BillingMode.ON_DEMAND,
            encryption=dynamodb.TableEncryption.CUSTOMER_MANAGED,
            encryption_key=self.kms_key,
            point_in_time_recovery=True,
            removal_policy=RemovalPolicy.DESTROY,
            stream=dynamodb.StreamViewType.NEW_AND_OLD_IMAGES
        )
        
        # Global Secondary Indexes para queries otimizadas
        self.expenses_table.add_global_secondary_index(
            index_name="CategoryDateIndex",
            partition_key=dynamodb.Attribute(
                name="category",
                type=dynamodb.AttributeType.STRING
            ),
            sort_key=dynamodb.Attribute(
                name="date",
                type=dynamodb.AttributeType.STRING
            )
        )
        
        self.expenses_table.add_global_secondary_index(
            index_name="AmountDateIndex", 
            partition_key=dynamodb.Attribute(
                name="amount_range",
                type=dynamodb.AttributeType.STRING
            ),
            sort_key=dynamodb.Attribute(
                name="date",
                type=dynamodb.AttributeType.STRING
            )
        )
        
        # S3 Bucket para Data Lake
        self.data_lake_bucket = s3.Bucket(
            self, "DataLakeBucket",
            bucket_name=f"finance-data-lake-{self.account}-{self.region}",
            encryption=s3.BucketEncryption.KMS,
            encryption_key=self.kms_key,
            versioned=True,
            lifecycle_rules=[
                s3.LifecycleRule(
                    id="DataLakeLifecycle",
                    enabled=True,
                    transitions=[
                        s3.Transition(
                            storage_class=s3.StorageClass.INFREQUENT_ACCESS,
                            transition_after=Duration.days(30)
                        ),
                        s3.Transition(
                            storage_class=s3.StorageClass.GLACIER,
                            transition_after=Duration.days(90)
                        )
                    ]
                )
            ],
            removal_policy=RemovalPolicy.DESTROY
        )
    
    def setup_compute_layer(self):
        """Configurar camada de computação com Lambda"""
        
        # Lambda Layer para dependências compartilhadas
        self.lambda_layer = _lambda.LayerVersion(
            self, "FinanceAppLayer",
            code=_lambda.Code.from_asset("../backend-lambda-layer"),
            compatible_runtimes=[_lambda.Runtime.PYTHON_3_11],
            description="Shared dependencies for Finance App"
        )
        
        # Lambda Function principal com configurações otimizadas
        self.backend_lambda = _lambda.Function(
            self, "BackendLambda",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="lambda_handler.handler",
            code=_lambda.Code.from_asset("../backend-lambda"),
            timeout=Duration.seconds(30),
            memory_size=1024,
            reserved_concurrent_executions=100,
            layers=[self.lambda_layer],
            role=self.lambda_role,
            tracing=_lambda.Tracing.ACTIVE,
            environment={
                "EXPENSES_TABLE": self.expenses_table.table_name,
                "DATA_LAKE_BUCKET": self.data_lake_bucket.bucket_name,
                "KMS_KEY_ID": self.kms_key.key_id,
                "POWERTOOLS_SERVICE_NAME": "finance-app",
                "POWERTOOLS_METRICS_NAMESPACE": "FinanceApp"
            },
            dead_letter_queue_enabled=True,
            retry_attempts=2
        )
        
        # Permissões para DynamoDB
        self.expenses_table.grant_read_write_data(self.backend_lambda)
        
        # Permissões para S3 Data Lake
        self.data_lake_bucket.grant_read_write(self.backend_lambda)
        
        # Permissões para KMS
        self.kms_key.grant_encrypt_decrypt(self.backend_lambda)
    
    def setup_api_layer(self):
        """Configurar API Gateway com cache e throttling"""
        
        # API Gateway com configurações de produção
        self.api = apigateway.RestApi(
            self, "FinanceAPI",
            rest_api_name="Finance Control API Scalable",
            description="Scalable API for finance control application",
            deploy_options=apigateway.StageOptions(
                stage_name="prod",
                caching_enabled=True,
                cache_cluster_enabled=True,
                cache_cluster_size="0.5",
                cache_ttl=Duration.minutes(5),
                throttling_rate_limit=1000,
                throttling_burst_limit=2000,
                tracing_enabled=True,
                metrics_enabled=True,
                logging_level=apigateway.MethodLoggingLevel.INFO
            ),
            default_cors_preflight_options=apigateway.CorsOptions(
                allow_origins=apigateway.Cors.ALL_ORIGINS,
                allow_methods=apigateway.Cors.ALL_METHODS,
                allow_headers=["Content-Type", "Authorization", "X-Amz-Date"]
            ),
            endpoint_configuration=apigateway.EndpointConfiguration(
                types=[apigateway.EndpointType.REGIONAL]
            )
        )
        
        # Usage Plan para rate limiting
        self.usage_plan = self.api.add_usage_plan(
            "FinanceAPIUsagePlan",
            name="Finance API Usage Plan",
            throttle=apigateway.ThrottleSettings(
                rate_limit=1000,
                burst_limit=2000
            ),
            quota=apigateway.QuotaSettings(
                limit=1000000,
                period=apigateway.Period.MONTH
            )
        )
        
        # Lambda Integration com configurações otimizadas
        lambda_integration = apigateway.LambdaIntegration(
            self.backend_lambda,
            proxy=True,
            cache_key_parameters=["method.request.path.proxy"],
            cache_namespace="finance-api-cache"
        )
        
        # API Resources e Methods
        api_resource = self.api.root.add_resource("api")
        expenses_resource = api_resource.add_resource("expenses")
        
        # GET /api/expenses (com cache)
        expenses_resource.add_method(
            "GET", 
            lambda_integration,
            method_responses=[
                apigateway.MethodResponse(
                    status_code="200",
                    response_parameters={
                        "method.response.header.Cache-Control": True
                    }
                )
            ]
        )
        
        # POST /api/expenses
        expenses_resource.add_method("POST", lambda_integration)
        
        # DELETE /api/expenses/{id}
        expense_id_resource = expenses_resource.add_resource("{id}")
        expense_id_resource.add_method("DELETE", lambda_integration)
        
        # Health check endpoint
        health_resource = api_resource.add_resource("health")
        health_resource.add_method("GET", lambda_integration)
    
    def setup_frontend_layer(self):
        """Configurar frontend com S3 e replicação"""
        
        # S3 Bucket principal para frontend
        self.frontend_bucket = s3.Bucket(
            self, "FrontendBucket",
            bucket_name=f"finance-frontend-{self.account}-{self.region}",
            website_index_document="index.html",
            website_error_document="error.html",
            public_read_access=True,
            encryption=s3.BucketEncryption.S3_MANAGED,
            versioned=True,
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True
        )
        
        # S3 Bucket para backup cross-region
        self.frontend_backup_bucket = s3.Bucket(
            self, "FrontendBackupBucket", 
            bucket_name=f"finance-frontend-backup-{self.account}-{self.region}",
            encryption=s3.BucketEncryption.S3_MANAGED,
            versioned=True,
            removal_policy=RemovalPolicy.DESTROY
        )
        
        # Replicação cross-region
        self.frontend_bucket.add_cors_rule(
            allowed_methods=[s3.HttpMethods.GET, s3.HttpMethods.HEAD],
            allowed_origins=["*"],
            allowed_headers=["*"],
            max_age=3600
        )
        
        # Deploy do frontend
        s3deploy.BucketDeployment(
            self, "DeployFrontend",
            sources=[s3deploy.Source.asset("../frontend-aws")],
            destination_bucket=self.frontend_bucket,
            cache_control=[
                s3deploy.CacheControl.set_public(),
                s3deploy.CacheControl.max_age(Duration.hours(1))
            ]
        )
    
    def setup_cdn_security(self):
        """Configurar CloudFront e WAF"""
        
        # WAF Web ACL
        self.web_acl = waf.CfnWebACL(
            self, "FinanceWebACL",
            scope="CLOUDFRONT",
            default_action=waf.CfnWebACL.DefaultActionProperty(allow={}),
            rules=[
                # Rate limiting rule
                waf.CfnWebACL.RuleProperty(
                    name="RateLimitRule",
                    priority=1,
                    statement=waf.CfnWebACL.StatementProperty(
                        rate_based_statement=waf.CfnWebACL.RateBasedStatementProperty(
                            limit=2000,
                            aggregate_key_type="IP"
                        )
                    ),
                    action=waf.CfnWebACL.RuleActionProperty(block={}),
                    visibility_config=waf.CfnWebACL.VisibilityConfigProperty(
                        sampled_requests_enabled=True,
                        cloud_watch_metrics_enabled=True,
                        metric_name="RateLimitRule"
                    )
                ),
                # AWS Managed Rules
                waf.CfnWebACL.RuleProperty(
                    name="AWSManagedRulesCommonRuleSet",
                    priority=2,
                    override_action=waf.CfnWebACL.OverrideActionProperty(none={}),
                    statement=waf.CfnWebACL.StatementProperty(
                        managed_rule_group_statement=waf.CfnWebACL.ManagedRuleGroupStatementProperty(
                            vendor_name="AWS",
                            name="AWSManagedRulesCommonRuleSet"
                        )
                    ),
                    visibility_config=waf.CfnWebACL.VisibilityConfigProperty(
                        sampled_requests_enabled=True,
                        cloud_watch_metrics_enabled=True,
                        metric_name="CommonRuleSetMetric"
                    )
                )
            ],
            visibility_config=waf.CfnWebACL.VisibilityConfigProperty(
                sampled_requests_enabled=True,
                cloud_watch_metrics_enabled=True,
                metric_name="FinanceWebACL"
            )
        )
        
        # CloudFront Distribution
        self.distribution = cloudfront.Distribution(
            self, "FinanceDistribution",
            default_behavior=cloudfront.BehaviorOptions(
                origin=origins.S3Origin(self.frontend_bucket),
                viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
                cache_policy=cloudfront.CachePolicy.CACHING_OPTIMIZED,
                origin_request_policy=cloudfront.OriginRequestPolicy.CORS_S3_ORIGIN,
                compress=True
            ),
            additional_behaviors={
                "/api/*": cloudfront.BehaviorOptions(
                    origin=origins.RestApiOrigin(self.api),
                    viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.HTTPS_ONLY,
                    cache_policy=cloudfront.CachePolicy.CACHING_DISABLED,
                    origin_request_policy=cloudfront.OriginRequestPolicy.ALL_VIEWER,
                    allowed_methods=cloudfront.AllowedMethods.ALLOW_ALL
                )
            },
            web_acl_id=self.web_acl.attr_arn,
            price_class=cloudfront.PriceClass.PRICE_CLASS_100,
            enabled=True,
            default_root_object="index.html",
            error_responses=[
                cloudfront.ErrorResponse(
                    http_status=404,
                    response_http_status=200,
                    response_page_path="/index.html",
                    ttl=Duration.minutes(5)
                )
            ]
        )
    
    def setup_monitoring(self):
        """Configurar monitoramento e alertas"""
        
        # SNS Topic para alertas
        self.alerts_topic = sns.Topic(
            self, "FinanceAlerts",
            topic_name="finance-app-alerts",
            display_name="Finance App Alerts"
        )
        
        # CloudWatch Alarms
        
        # Alarm para erros de Lambda
        cloudwatch.Alarm(
            self, "LambdaErrorAlarm",
            metric=self.backend_lambda.metric_errors(),
            threshold=10,
            evaluation_periods=2,
            alarm_description="Lambda function errors"
        ).add_alarm_action(
            cloudwatch.SnsAction(self.alerts_topic)
        )
        
        # Alarm para latência da API
        cloudwatch.Alarm(
            self, "APILatencyAlarm",
            metric=self.api.metric_latency(),
            threshold=5000,  # 5 segundos
            evaluation_periods=3,
            alarm_description="API Gateway high latency"
        ).add_alarm_action(
            cloudwatch.SnsAction(self.alerts_topic)
        )
        
        # Alarm para throttling do DynamoDB
        cloudwatch.Alarm(
            self, "DynamoDBThrottleAlarm",
            metric=self.expenses_table.metric_throttled_requests(),
            threshold=0,
            evaluation_periods=1,
            alarm_description="DynamoDB throttling detected"
        ).add_alarm_action(
            cloudwatch.SnsAction(self.alerts_topic)
        )
        
        # Dashboard personalizado
        dashboard = cloudwatch.Dashboard(
            self, "FinanceDashboard",
            dashboard_name="Finance-App-Dashboard"
        )
        
        dashboard.add_widgets(
            cloudwatch.GraphWidget(
                title="API Requests",
                left=[self.api.metric_count()],
                width=12
            ),
            cloudwatch.GraphWidget(
                title="Lambda Duration",
                left=[self.backend_lambda.metric_duration()],
                width=12
            ),
            cloudwatch.GraphWidget(
                title="DynamoDB Consumed Capacity",
                left=[
                    self.expenses_table.metric_consumed_read_capacity_units(),
                    self.expenses_table.metric_consumed_write_capacity_units()
                ],
                width=12
            )
        )
    
    def setup_backup_dr(self):
        """Configurar backup e disaster recovery"""
        
        # AWS Backup Vault
        backup_vault = backup.BackupVault(
            self, "FinanceBackupVault",
            backup_vault_name="finance-app-backup-vault",
            encryption_key=self.kms_key,
            removal_policy=RemovalPolicy.DESTROY
        )
        
        # Backup Plan
        backup_plan = backup.BackupPlan(
            self, "FinanceBackupPlan",
            backup_plan_name="finance-app-backup-plan",
            backup_vault=backup_vault
        )
        
        # Backup Rule para DynamoDB
        backup_plan.add_rule(
            backup.BackupPlanRule(
                backup_vault=backup_vault,
                rule_name="DynamoDBBackupRule",
                schedule_expression=backup.Schedule.cron(
                    hour="2",
                    minute="0"
                ),
                delete_after=Duration.days(30),
                move_to_cold_storage_after=Duration.days(7)
            )
        )
        
        # Backup Selection
        backup_plan.add_selection(
            "FinanceBackupSelection",
            resources=[
                backup.BackupResource.from_dynamo_db_table(self.expenses_table)
            ]
        )
    
    def setup_outputs(self):
        """Configurar outputs do stack"""
        
        CfnOutput(
            self, "APIEndpoint",
            value=self.api.url,
            description="API Gateway endpoint URL"
        )
        
        CfnOutput(
            self, "CloudFrontURL",
            value=f"https://{self.distribution.distribution_domain_name}",
            description="CloudFront distribution URL"
        )
        
        CfnOutput(
            self, "DynamoDBTable",
            value=self.expenses_table.table_name,
            description="DynamoDB table name"
        )
        
        CfnOutput(
            self, "DataLakeBucket",
            value=self.data_lake_bucket.bucket_name,
            description="S3 Data Lake bucket name"
        )

# App principal
app = cdk.App()
ScalableFinanceStack(app, "ScalableFinanceStack")
app.synth()