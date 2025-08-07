from aws_cdk import (
    Stack,
    CfnOutput,
    Duration,
    RemovalPolicy,
    aws_cognito as cognito,
    aws_iam as iam,
)
from constructs import Construct


class CognitoCdkPythonSampleStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # User Pool の作成
        self.user_pool = cognito.UserPool(
            self, "UserPool",
            user_pool_name="MyAppUserPool",
            # サインインの設定
            sign_in_aliases=cognito.SignInAliases(
                email=True,
                username=True
            ),
            # セルフサインアップの設定
            self_sign_up_enabled=True,
            # ユーザー検証の設定
            user_verification=cognito.UserVerificationConfig(
                email_subject="アカウント認証のお知らせ",
                email_body="認証コード: {####}",
                email_style=cognito.VerificationEmailStyle.CODE
            ),
            # パスワードポリシー
            password_policy=cognito.PasswordPolicy(
                min_length=8,
                require_lowercase=True,
                require_uppercase=True,
                require_digits=True,
                require_symbols=True
            ),
            # アカウント回復の設定
            account_recovery=cognito.AccountRecovery.EMAIL_ONLY,
            # 標準属性
            standard_attributes=cognito.StandardAttributes(
                email=cognito.StandardAttribute(
                    required=True,
                    mutable=True
                ),
                given_name=cognito.StandardAttribute(
                    required=False,
                    mutable=True
                ),
                family_name=cognito.StandardAttribute(
                    required=False,
                    mutable=True
                )
            ),
            # カスタム属性
            custom_attributes={
                "department": cognito.StringAttribute(
                    min_len=1,
                    max_len=50,
                    mutable=True
                )
            },
            # MFA設定
            mfa=cognito.Mfa.OPTIONAL,
            mfa_second_factor=cognito.MfaSecondFactor(
                sms=True,
                otp=True
            ),
            # デバイストラッキング
            device_tracking=cognito.DeviceTracking(
                challenge_required_on_new_device=True,
                device_only_remembered_on_user_prompt=False
            ),
            # 削除保護
            removal_policy=RemovalPolicy.RETAIN
        )

        # User Pool Client の作成
        self.user_pool_client = self.user_pool.add_client(
            "UserPoolClient",
            user_pool_client_name="MyAppClient",
            # 認証フロー
            auth_flows=cognito.AuthFlow(
                user_password=True,
                user_srp=True,
                custom=True,
                admin_user_password=True
            ),
            # OAuth設定
            o_auth=cognito.OAuthSettings(
                flows=cognito.OAuthFlows(
                    authorization_code_grant=True,
                    implicit_code_grant=True
                ),
                scopes=[
                    cognito.OAuthScope.EMAIL,
                    cognito.OAuthScope.OPENID,
                    cognito.OAuthScope.PROFILE
                ],
                callback_urls=[
                    "http://localhost:3000/callback",
                    "https://yourapp.example.com/callback"
                ],
                logout_urls=[
                    "http://localhost:3000/signout",
                    "https://yourapp.example.com/signout"
                ]
            ),
            # トークンの有効期限
            access_token_validity=Duration.hours(1),
            id_token_validity=Duration.hours(1),
            refresh_token_validity=Duration.days(30),
            # セキュリティ設定
            prevent_user_existence_errors=True,
            # 読み書き属性
            read_attributes=cognito.ClientAttributes().with_standard_attributes(
                email=True,
                given_name=True,
                family_name=True
            ).with_custom_attributes("department"),
            write_attributes=cognito.ClientAttributes().with_standard_attributes(
                email=True,
                given_name=True,
                family_name=True
            ).with_custom_attributes("department")
        )

        # User Pool Domain の作成（Hosted UI用）
        user_pool_domain = self.user_pool.add_domain(
            "UserPoolDomain",
            cognito_domain=cognito.CognitoDomainOptions(
                domain_prefix="myapp-auth-domain"  # 一意である必要があります
            )
        )

        # Identity Pool の作成
        self.identity_pool = cognito.CfnIdentityPool(
            self, "IdentityPool",
            identity_pool_name="MyAppIdentityPool",
            allow_unauthenticated_identities=False,
            cognito_identity_providers=[
                cognito.CfnIdentityPool.CognitoIdentityProviderProperty(
                    client_id=self.user_pool_client.user_pool_client_id,
                    provider_name=self.user_pool.user_pool_provider_name,
                    server_side_token_check=True
                )
            ]
        )

        # 認証済みユーザー用のロール
        authenticated_role = iam.Role(
            self, "AuthenticatedRole",
            assumed_by=iam.FederatedPrincipal(
                "cognito-identity.amazonaws.com",
                conditions={
                    "StringEquals": {
                        "cognito-identity.amazonaws.com:aud": self.identity_pool.ref
                    },
                    "ForAnyValue:StringLike": {
                        "cognito-identity.amazonaws.com:amr": "authenticated"
                    }
                },
                assume_role_action="sts:AssumeRoleWithWebIdentity"
            ),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name("AmazonS3ReadOnlyAccess")
                # 必要に応じて他のポリシーを追加
            ]
        )

        # 未認証ユーザー用のロール（必要に応じて）
        unauthenticated_role = iam.Role(
            self, "UnauthenticatedRole",
            assumed_by=iam.FederatedPrincipal(
                "cognito-identity.amazonaws.com",
                conditions={
                    "StringEquals": {
                        "cognito-identity.amazonaws.com:aud": self.identity_pool.ref
                    },
                    "ForAnyValue:StringLike": {
                        "cognito-identity.amazonaws.com:amr": "unauthenticated"
                    }
                },
                assume_role_action="sts:AssumeRoleWithWebIdentity"
            )
        )

        # Identity Pool とロールの関連付け
        cognito.CfnIdentityPoolRoleAttachment(
            self, "IdentityPoolRoleAttachment",
            identity_pool_id=self.identity_pool.ref,
            roles={
                "authenticated": authenticated_role.role_arn,
                "unauthenticated": unauthenticated_role.role_arn
            }
        )

        # 出力
        CfnOutput(
            self, "UserPoolId",
            value=self.user_pool.user_pool_id,
            description="User Pool ID"
        )

        CfnOutput(
            self, "UserPoolClientId",
            value=self.user_pool_client.user_pool_client_id,
            description="User Pool Client ID"
        )

        CfnOutput(
            self, "IdentityPoolId",
            value=self.identity_pool.ref,
            description="Identity Pool ID"
        )

        CfnOutput(
            self, "UserPoolDomain",
            value=f"https://{user_pool_domain.domain_name}.auth.{self.region}.amazoncognito.com",
            description="User Pool Domain URL"
        )
