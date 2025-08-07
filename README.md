# Cognito CDK (Python) 導入手順

## 前提条件

- AWS CLIがインストールされ、設定済みであること
  - `aws configure`
- Python 3.7以上がインストールされていること
  - `python -v`
- Node.js 14.15.0以上がインストールされていること（CDK CLI用）
  - `node -v`

## 1. AWS CDK CLIのインストール

```bash
npm install -g aws-cdk
```

## 2. プロジェクトの初期化(済み、skipしてください)

新しいディレクトリを作成し、CDKプロジェクトを初期化：

```bash
mkdir cognito-cdk-project
cd cognito-cdk-project
cdk init app --language python
```

cdk.jsonのcontextブロックに下記を追加

```
    "@aws-cdk/core:bootstrapQualifier": "cg-py-smpl"

```


## 3. 仮想環境のアクティベート

```bash
# macOS/Linux
if [ ! -e .venv\Scripts\activate ] ; then python3 -m venv venv; fi
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

## 4. 依存関係のインストール

`requirements.txt`を確認し、必要なパッケージをインストール：

```bash
pip install -r requirements.txt
```

## CDKのブートストラップ（初回のみ）

```bash
# カスタムqualifierでbootstrap
cdk bootstrap --qualifier cognito-cdk-python
```

## 5. ファイル構成

プロジェクト構成は以下のようになります：

```
cognito-cdk-project/
├── app.py                    # メインアプリケーション
├── cognito_cdk_project/
│   ├── __init__.py
│   └── cognito_stack.py      # Cognitoスタック
├── requirements.txt
├── cdk.json
└── README.md
```

## 6. メインアプリケーションファイルの作成

`app.py`を以下の内容で作成または更新：

```text
import os
import aws_cdk as cdk
from cognito_cdk_project.cognito_stack import CognitoStack

app = cdk.App()

CognitoStack(
    app, "CognitoStack",
    env=cdk.Environment(
        account=os.getenv('CDK_DEFAULT_ACCOUNT'),
        region=os.getenv('CDK_DEFAULT_REGION')
    )
)

app.synth()
```

## 7. Cognitoスタックファイルの作成
サンプルとしてClaude Codeで作成したCodeを使用しています。

`cognito_cdk_project/cognito_stack.py`に上記のCognitoスタックコードを貼り付けます。

## 8. 設定のカスタマイズ

コードを実際の環境に合わせて変更：

- `domain_prefix`: 一意の値に変更（例: "your-company-auth-domain"）
- `callback_urls`, `logout_urls`: 実際のアプリケーションURLに変更
- IAMポリシー: 必要なAWSサービスへのアクセス権限を追加

## 10. スタックのデプロイ

```bash
# 変更内容を確認
cdk diff

# デプロイ可能なstackの一覧
cdk list

# デプロイ実行、スタックを付与しない場合はすべて
cdk deploy CognitoCdkPythonSampleStack
```

デプロイが完了すると、以下の出力が表示されます：
- User Pool ID
- User Pool Client ID
- Identity Pool ID
- User Pool Domain URL

## 11. スタックの削除（必要時）

```bash
cdk destroy
```

## トラブルシューティング

### よくあるエラーと対処法

1. **Domain Prefix が既に使用されている**
   ```
   InvalidParameterException: Domain already exists
   ```
   → `domain_prefix`を別の一意な値に変更してください

2. **権限エラー**
   ```
   AccessDenied
   ```
   → AWS CLIの認証情報とIAM権限を確認してください

3. **Python依存関係エラー**
   ```
   ModuleNotFoundError
   ```
   → 仮想環境がアクティベートされているか、依存関係が正しくインストールされているか確認してください

## 次のステップ

1. **アプリケーションとの統合**：
    - AWS Amplify
    - boto3（Python SDK）
    - JavaScript SDK

2. **Lambda トリガーの追加**：
    - Pre Sign-up
    - Post Confirmation
    - Pre Authentication

3. **ソーシャルログインの設定**：
    - Google
    - Facebook
    - Apple

4. **高度な設定**：
    - SAML統合
    - カスタム認証チャレンジ
    - 適応認証

## 参考資料

- [AWS CDK Python Developer Guide](https://docs.aws.amazon.com/cdk/v2/guide/work-with-cdk-python.html)
- [Amazon Cognito Developer Guide](https://docs.aws.amazon.com/cognito/latest/developerguide/)
- [AWS CDK Cognito Construct Library](https://docs.aws.amazon.com/cdk/api/v2/python/aws_cdk.aws_cognito.html)

## 残課題
環境ごとの切り分けの話
