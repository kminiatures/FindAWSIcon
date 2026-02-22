#!/usr/bin/env python3
"""
AWS Icon Manifest Generator
Scans the assets directory and produces icons-data.js
"""

import os
import re
import json

BASE_DIR = "assets/aws/Asset-Package_07312025"

# ─────────────────────────────────────────────
# Japanese keyword mapping
# ─────────────────────────────────────────────

CATEGORY_JA = {
    "Analytics": ["分析", "アナリティクス", "データ分析"],
    "App-Integration": ["アプリ統合", "統合", "連携", "インテグレーション"],
    "Artificial-Intelligence": ["人工知能", "AI", "機械学習", "ML", "ディープラーニング", "生成AI"],
    "Blockchain": ["ブロックチェーン"],
    "Business-Applications": ["ビジネスアプリケーション", "業務アプリ"],
    "Cloud-Financial-Management": ["コスト管理", "課金管理", "財務", "請求"],
    "Compute": ["コンピューティング", "計算", "サーバー", "仮想マシン"],
    "Containers": ["コンテナ", "Docker", "Kubernetes", "k8s"],
    "Customer-Enablement": ["カスタマーサポート", "サポート", "顧客支援"],
    "Database": ["データベース", "DB", "データ"],
    "Developer-Tools": ["開発ツール", "開発者ツール", "デベロッパーツール", "CI/CD"],
    "End-User-Computing": ["仮想デスクトップ", "エンドユーザー", "デスクトップ"],
    "Front-End-Web-Mobile": ["フロントエンド", "ウェブ", "モバイル", "Web"],
    "Games": ["ゲーム"],
    "General-Icons": ["一般", "汎用"],
    "Internet-of-Things": ["IoT", "モノのインターネット"],
    "Management-Governance": ["管理", "ガバナンス", "監視", "運用"],
    "Media-Services": ["メディア", "動画", "ストリーミング", "映像"],
    "Migration-Modernization": ["移行", "マイグレーション", "モダナイゼーション"],
    "Networking-Content-Delivery": ["ネットワーク", "CDN", "コンテンツ配信", "通信"],
    "Quantum-Technologies": ["量子", "量子コンピュータ", "量子技術"],
    "Satellite": ["衛星", "宇宙"],
    "Security-Identity-Compliance": ["セキュリティ", "認証", "認可", "コンプライアンス", "セキュア"],
    "Storage": ["ストレージ", "保存", "ディスク", "バックアップ"],
}

SERVICE_JA = {
    # Analytics
    "Amazon-Athena": ["クエリ", "サーバーレスSQL", "S3クエリ", "アテナ"],
    "Amazon-CloudSearch": ["検索", "全文検索", "クラウドサーチ"],
    "Amazon-Data-Firehose": ["ストリーミング取り込み", "データ転送", "Firehose"],
    "Amazon-DataZone": ["データカタログ", "データガバナンス", "DataZone"],
    "Amazon-EMR": ["Hadoop", "Spark", "ビッグデータ", "EMR"],
    "Amazon-FinSpace": ["金融データ", "金融分析", "FinSpace"],
    "Amazon-Kinesis": ["ストリーミング", "リアルタイム", "データストリーム", "Kinesis"],
    "Amazon-Kinesis-Data-Streams": ["ストリーミング", "リアルタイム"],
    "Amazon-Kinesis-Video-Streams": ["動画ストリーミング", "映像"],
    "Amazon-OpenSearch-Service": ["検索", "Elasticsearch", "ログ分析", "OpenSearch"],
    "Amazon-QuickSight": ["BI", "ダッシュボード", "可視化", "QuickSight"],
    "Amazon-Redshift": ["データウェアハウス", "DWH", "BI", "Redshift"],
    "Amazon-SageMaker": ["機械学習", "ML", "モデル訓練", "AI", "SageMaker"],
    "AWS-Clean-Rooms": ["データコラボレーション", "プライバシー", "クリーンルーム"],
    "AWS-Data-Exchange": ["データ共有", "マーケットプレイス"],
    "AWS-Entity-Resolution": ["データマッチング", "名寄せ"],
    "AWS-Glue": ["ETL", "データ変換", "データカタログ", "Glue"],
    "AWS-Glue-DataBrew": ["データ準備", "データクレンジング"],
    "AWS-Lake-Formation": ["データレイク", "S3", "ガバナンス"],
    # App Integration
    "Amazon-AppFlow": ["SaaS連携", "データ統合", "AppFlow"],
    "Amazon-EventBridge": ["イベント", "イベント駆動", "メッセージング"],
    "Amazon-MQ": ["メッセージブローカー", "ActiveMQ", "RabbitMQ"],
    "Amazon-Simple-Notification-Service": ["通知", "プッシュ通知", "SNS", "メッセージング"],
    "Amazon-Simple-Queue-Service": ["キュー", "メッセージキュー", "SQS", "非同期"],
    "AWS-AppSync": ["GraphQL", "API", "リアルタイム"],
    "AWS-B2B-Data-Interchange": ["B2B", "EDI", "データ交換"],
    "AWS-Express-Workflows": ["ワークフロー", "ステートマシン"],
    "AWS-Step-Functions": ["ワークフロー", "ステートマシン", "オーケストレーション"],
    # AI / ML
    "Amazon-Bedrock": ["生成AI", "LLM", "基盤モデル", "AI", "テキスト生成"],
    "Amazon-Q": ["AI", "チャット", "生成AI", "コパイロット"],
    "Amazon-Comprehend": ["自然言語処理", "NLP", "テキスト解析"],
    "Amazon-Rekognition": ["画像認識", "顔認識", "物体検出"],
    "Amazon-Polly": ["音声合成", "テキスト読み上げ", "TTS"],
    "Amazon-Transcribe": ["音声認識", "文字起こし", "STT"],
    "Amazon-Translate": ["翻訳", "機械翻訳", "言語"],
    "Amazon-Lex": ["チャットボット", "会話AI", "音声認識"],
    "Amazon-Textract": ["OCR", "文書解析", "テキスト抽出"],
    "Amazon-Personalize": ["レコメンド", "パーソナライズ", "推薦"],
    "Amazon-Forecast": ["需要予測", "時系列予測"],
    "Amazon-Fraud-Detector": ["不正検知", "詐欺検出"],
    "AWS-DeepRacer": ["強化学習", "自動運転"],
    # Compute
    "Amazon-EC2": ["仮想マシン", "仮想サーバー", "インスタンス", "EC2"],
    "AWS-Lambda": ["サーバーレス", "関数", "ファンクション", "FaaS", "ラムダ"],
    "AWS-Fargate": ["サーバーレスコンテナ", "コンテナ", "Fargate"],
    "AWS-Batch": ["バッチ処理", "バッチジョブ"],
    "AWS-Elastic-Beanstalk": ["PaaS", "アプリデプロイ", "Beanstalk"],
    "Amazon-Lightsail": ["VPS", "仮想サーバー", "シンプル"],
    "AWS-App-Runner": ["コンテナアプリ", "サーバーレス"],
    "AWS-Outposts": ["オンプレミス", "ハイブリッド", "Outposts"],
    "AWS-Wavelength": ["5G", "エッジ", "低遅延"],
    "AWS-Local-Zones": ["エッジ", "低遅延", "ローカルゾーン"],
    # Containers
    "Amazon-ECS": ["コンテナ", "Docker", "ECS"],
    "Amazon-EKS": ["Kubernetes", "k8s", "コンテナ", "EKS"],
    "Amazon-ECR": ["コンテナレジストリ", "Docker", "イメージ", "ECR"],
    "AWS-App2Container": ["コンテナ移行", "モダナイゼーション"],
    "Red-Hat-OpenShift-Service-on-AWS": ["OpenShift", "Kubernetes", "コンテナ"],
    # Database
    "Amazon-RDS": ["リレーショナルデータベース", "RDS", "MySQL", "PostgreSQL", "SQL"],
    "Amazon-DynamoDB": ["NoSQL", "キーバリュー", "DynamoDB"],
    "Amazon-ElastiCache": ["キャッシュ", "Redis", "Memcached", "インメモリ"],
    "Amazon-DocumentDB": ["MongoDB", "ドキュメントDB", "NoSQL"],
    "Amazon-Neptune": ["グラフDB", "グラフデータベース", "Neptune"],
    "Amazon-Keyspaces": ["Cassandra", "ワイドカラム", "NoSQL"],
    "Amazon-MemoryDB": ["Redis", "インメモリDB", "メモリ"],
    "Amazon-Timestream": ["時系列DB", "IoTデータ", "時系列"],
    "AWS-Database-Migration-Service": ["DB移行", "マイグレーション", "DMS"],
    "Amazon-Aurora": ["MySQL", "PostgreSQL", "高可用性DB", "Aurora"],
    # Developer Tools
    "AWS-CodePipeline": ["CI/CD", "パイプライン", "デプロイ自動化"],
    "AWS-CodeBuild": ["ビルド", "CI", "コンパイル", "テスト"],
    "AWS-CodeDeploy": ["デプロイ", "CD", "リリース"],
    "AWS-CodeCommit": ["Git", "ソースコード", "リポジトリ", "バージョン管理"],
    "AWS-CodeArtifact": ["パッケージ管理", "npm", "Maven", "アーティファクト"],
    "AWS-Cloud9": ["クラウドIDE", "開発環境", "IDE"],
    "AWS-CloudShell": ["シェル", "CLI", "ターミナル"],
    "AWS-X-Ray": ["トレーシング", "デバッグ", "パフォーマンス分析"],
    "Amazon-CodeGuru": ["コードレビュー", "パフォーマンス", "AI開発支援"],
    "AWS-CodeStar": ["プロジェクト管理", "開発環境"],
    # Networking
    "Amazon-VPC": ["仮想プライベートクラウド", "VPC", "ネットワーク", "サブネット"],
    "Amazon-CloudFront": ["CDN", "コンテンツ配信", "キャッシュ", "CloudFront"],
    "Amazon-Route-53": ["DNS", "ドメイン", "ルーティング", "Route53"],
    "AWS-Direct-Connect": ["専用線", "オンプレミス接続", "ハイブリッドクラウド"],
    "AWS-VPN": ["VPN", "暗号化", "セキュア接続"],
    "AWS-Transit-Gateway": ["VPC間接続", "ハブアンドスポーク", "ネットワーク"],
    "Elastic-Load-Balancing": ["ロードバランサー", "負荷分散", "ELB", "ALB", "NLB"],
    "AWS-PrivateLink": ["プライベート接続", "エンドポイント"],
    "AWS-Global-Accelerator": ["グローバル配信", "低遅延", "Anycast"],
    "Amazon-API-Gateway": ["API", "REST", "WebSocket", "APIゲートウェイ"],
    # Security
    "AWS-IAM": ["認証", "認可", "権限管理", "ユーザー管理", "IAM", "アクセス制御"],
    "AWS-WAF": ["WAF", "ファイアウォール", "攻撃防御", "Webアプリ保護"],
    "AWS-Shield": ["DDoS", "セキュリティ", "攻撃防御", "Shield"],
    "AWS-Secrets-Manager": ["シークレット", "パスワード", "認証情報管理"],
    "AWS-KMS": ["暗号化", "鍵管理", "KMS", "セキュリティ"],
    "Amazon-GuardDuty": ["脅威検出", "セキュリティ監視", "GuardDuty"],
    "AWS-Security-Hub": ["セキュリティ統合", "コンプライアンス"],
    "Amazon-Inspector": ["脆弱性スキャン", "セキュリティ診断"],
    "Amazon-Macie": ["データ分類", "個人情報保護", "S3セキュリティ"],
    "AWS-Certificate-Manager": ["SSL", "TLS", "証明書", "HTTPS"],
    "AWS-CloudHSM": ["HSM", "ハードウェアセキュリティ", "暗号化"],
    "AWS-Firewall-Manager": ["ファイアウォール管理", "WAF管理"],
    "Amazon-Cognito": ["認証", "ユーザー管理", "ソーシャルログイン", "Cognito"],
    "AWS-Single-Sign-On": ["SSO", "シングルサインオン", "IAM Identity Center"],
    "AWS-IAM-Identity-Center": ["SSO", "シングルサインオン", "Identity Center"],
    "Amazon-Detective": ["セキュリティ調査", "フォレンジック"],
    # Storage
    "Amazon-S3": ["オブジェクトストレージ", "バケット", "ファイル", "S3"],
    "Amazon-EFS": ["ファイルシステム", "NFS", "共有ストレージ", "EFS"],
    "Amazon-EBS": ["ブロックストレージ", "ディスク", "EC2ストレージ", "EBS"],
    "AWS-Storage-Gateway": ["ハイブリッドストレージ", "オンプレミス", "ゲートウェイ"],
    "AWS-Backup": ["バックアップ", "データ保護", "リカバリ"],
    "Amazon-S3-Glacier": ["アーカイブ", "低コストストレージ", "長期保存", "Glacier"],
    "AWS-Snowball": ["データ転送", "オフライン", "エッジ", "Snowball"],
    "AWS-Snowflake": ["データ転送", "大容量"],
    "AWS-Transfer-Family": ["ファイル転送", "SFTP", "FTP"],
    # Management
    "Amazon-CloudWatch": ["監視", "ログ", "メトリクス", "アラート", "CloudWatch"],
    "AWS-CloudTrail": ["監査", "ログ記録", "コンプライアンス", "APIログ"],
    "AWS-CloudFormation": ["IaC", "インフラ自動化", "テンプレート", "CloudFormation"],
    "AWS-Systems-Manager": ["システム管理", "パッチ管理", "自動化", "SSM"],
    "AWS-Config": ["設定管理", "コンプライアンス", "リソース追跡"],
    "AWS-Organizations": ["マルチアカウント", "組織管理", "Organizations"],
    "AWS-Control-Tower": ["ランディングゾーン", "ガバナンス", "マルチアカウント"],
    "AWS-Service-Catalog": ["サービスカタログ", "セルフサービス", "承認済みリソース"],
    "AWS-Trusted-Advisor": ["コスト最適化", "セキュリティ推奨", "ベストプラクティス"],
    "AWS-Auto-Scaling": ["オートスケール", "自動スケーリング", "負荷対応"],
    "AWS-License-Manager": ["ライセンス管理", "ソフトウェアライセンス"],
    "Amazon-CloudFormation": ["IaC", "インフラコード", "スタック"],
    # End User Computing
    "Amazon-WorkSpaces": ["仮想デスクトップ", "VDI", "リモートワーク", "デスクトップ"],
    "Amazon-AppStream": ["アプリストリーミング", "クラウドPC"],
    "Amazon-WorkDocs": ["文書共有", "コラボレーション"],
    # Migration
    "AWS-Migration-Hub": ["移行", "マイグレーション", "Migration Hub"],
    "AWS-Application-Migration-Service": ["サーバー移行", "リフトアンドシフト"],
    "AWS-Database-Migration-Service": ["DB移行", "データベース移行", "DMS"],
    "AWS-DataSync": ["データ同期", "データ転送", "オンプレ連携"],
    "AWS-Transfer-Family": ["ファイル転送", "SFTP"],
    # Business Applications
    "Amazon-WorkMail": ["メール", "カレンダー", "グループウェア"],
    "Amazon-Chime": ["ビデオ会議", "チャット", "通話"],
    "Amazon-Connect": ["コールセンター", "カスタマーサポート", "IVR", "CTI"],
    "AWS-Supply-Chain": ["サプライチェーン", "在庫管理"],
    "Amazon-Pinpoint": ["マーケティング", "プッシュ通知", "メール配信"],
    "Amazon-SES": ["メール送信", "トランザクションメール", "SES"],
    "Amazon-Honeycode": ["ノーコード", "アプリ作成"],
    # IoT
    "AWS-IoT-Core": ["IoT", "デバイス接続", "MQTT"],
    "AWS-IoT-Greengrass": ["エッジコンピューティング", "IoTエッジ"],
    "AWS-IoT-Analytics": ["IoTデータ分析", "センサーデータ"],
    "AWS-IoT-Events": ["IoTイベント", "デバイス状態"],
    "AWS-IoT-SiteWise": ["産業IoT", "工場", "設備監視"],
    # Media
    "AWS-Elemental-MediaConvert": ["動画変換", "トランスコード"],
    "AWS-Elemental-MediaLive": ["ライブ配信", "放送"],
    "AWS-Elemental-MediaPackage": ["動画配信", "HLS", "DASH"],
    "Amazon-Interactive-Video-Service": ["ライブ配信", "低遅延動画"],
    # Frontend/Web
    "AWS-Amplify": ["フロントエンド", "モバイルバックエンド", "Amplify"],
    "Amazon-Location-Service": ["位置情報", "地図", "ジオコーディング"],
}

def clean_name(s):
    """Replace hyphens with spaces and clean up the name."""
    return re.sub(r'-+', ' ', s).strip()

def extract_arch_service(filename, category_slug):
    """
    Arch_Amazon-Athena_64.svg → name='Amazon Athena', slug='Amazon-Athena'
    """
    # Remove prefix and suffix
    m = re.match(r'^Arch_(.+)_\d+\.svg$', filename)
    if not m:
        return None, None
    slug = m.group(1)
    return clean_name(slug), slug

def extract_resource(filename):
    """
    Res_Amazon-Athena_Data-Source-Connectors_48.svg
    → service_slug='Amazon-Athena', resource='Data Source Connectors'
    """
    m = re.match(r'^Res_(.+)_\d+\.svg$', filename)
    if not m:
        return None, None, None
    inner = m.group(1)  # e.g. 'Amazon-Athena_Data-Source-Connectors' OR 'AWS-Data-Exchange-for-APIs'
    parts = inner.split('_', 1)
    service_slug = parts[0]
    resource_name = clean_name(parts[1]) if len(parts) > 1 else None
    return service_slug, clean_name(service_slug), resource_name

def extract_group(filename):
    """
    AWS-Account_32.svg → 'AWS Account'
    """
    m = re.match(r'^(.+)_\d+\.svg$', filename)
    if not m:
        return None
    return clean_name(m.group(1))

def extract_category_icon(filename):
    """
    Arch-Category_Analytics_64.svg → 'Analytics'
    """
    m = re.match(r'^Arch-Category_(.+)_\d+\.svg$', filename)
    if not m:
        return None
    return clean_name(m.group(1))

def build_tags(name, category_slug, service_slug=None, resource_name=None):
    """Build searchable tag list in English and Japanese."""
    tags = []
    name_lower = name.lower()

    # English: name itself, individual words, category
    tags.append(name)
    tags.extend(name.split())
    tags.append(category_slug.replace('-', ' '))

    if resource_name:
        tags.append(resource_name)
        tags.extend(resource_name.split())

    # Japanese: category keywords
    cat_ja = CATEGORY_JA.get(category_slug, [])
    tags.extend(cat_ja)

    # Japanese: service keywords
    if service_slug and service_slug in SERVICE_JA:
        tags.extend(SERVICE_JA[service_slug])
    # Also try matching without prefix (Amazon-/AWS-)
    if service_slug:
        bare = re.sub(r'^(Amazon|AWS)-', '', service_slug)
        bare_key = 'Amazon-' + bare
        if bare_key in SERVICE_JA:
            tags.extend(SERVICE_JA[bare_key])
        bare_key2 = 'AWS-' + bare
        if bare_key2 in SERVICE_JA:
            tags.extend(SERVICE_JA[bare_key2])

    # Deduplicate while preserving order
    seen = set()
    result = []
    for t in tags:
        if t and t.lower() not in seen:
            seen.add(t.lower())
            result.append(t)
    return result

def main():
    icons = []
    base = BASE_DIR

    # ── 1. Architecture Service Icons (64px SVG only) ────────────────────
    svc_root = os.path.join(base, "Architecture-Service-Icons_07312025")
    for cat_dir in sorted(os.listdir(svc_root)):
        if not cat_dir.startswith("Arch_"):
            continue
        cat_slug = cat_dir.replace("Arch_", "")
        size_dir = os.path.join(svc_root, cat_dir, "64")
        if not os.path.isdir(size_dir):
            continue
        for fn in sorted(os.listdir(size_dir)):
            if not fn.endswith(".svg"):
                continue
            name, slug = extract_arch_service(fn, cat_slug)
            if not name:
                continue
            path = f"{svc_root}/{cat_dir}/64/{fn}"
            icons.append({
                "id": f"svc_{slug}",
                "name": name,
                "type": "service",
                "category": clean_name(cat_slug),
                "categorySlug": cat_slug,
                "path": path,
                "tags": build_tags(name, cat_slug, slug),
            })

    # ── 2. Resource Icons (48px SVG, flat in category folder) ────────────
    res_root = os.path.join(base, "Resource-Icons_07312025")
    for cat_dir in sorted(os.listdir(res_root)):
        if not cat_dir.startswith("Res_"):
            continue
        cat_slug = cat_dir.replace("Res_", "")
        cat_path = os.path.join(res_root, cat_dir)
        for fn in sorted(os.listdir(cat_path)):
            if not fn.endswith(".svg"):
                continue
            svc_slug, svc_name, res_name = extract_resource(fn)
            if not svc_name:
                continue
            display = f"{svc_name} — {res_name}" if res_name else svc_name
            path = f"{cat_path}/{fn}"
            icons.append({
                "id": f"res_{fn.replace('.svg','')}",
                "name": display,
                "serviceName": svc_name,
                "resourceName": res_name,
                "type": "resource",
                "category": clean_name(cat_slug),
                "categorySlug": cat_slug,
                "path": path,
                "tags": build_tags(display, cat_slug, svc_slug, res_name),
            })

    # ── 3. Architecture Group Icons (32px SVG) ────────────────────────────
    grp_root = os.path.join(base, "Architecture-Group-Icons_07312025")
    for fn in sorted(os.listdir(grp_root)):
        if not fn.endswith("_32.svg"):
            continue
        name = extract_group(fn)
        if not name:
            continue
        path = f"{grp_root}/{fn}"
        icons.append({
            "id": f"grp_{fn.replace('.svg','')}",
            "name": name,
            "type": "group",
            "category": "Group",
            "categorySlug": "Group",
            "path": path,
            "tags": build_tags(name, "Group"),
        })

    # ── 4. Category Icons (64px SVG) ──────────────────────────────────────
    cat_root = os.path.join(base, "Category-Icons_07312025", "Arch-Category_64")
    if os.path.isdir(cat_root):
        for fn in sorted(os.listdir(cat_root)):
            if not fn.endswith(".svg"):
                continue
            name = extract_category_icon(fn)
            if not name:
                continue
            path = f"{cat_root}/{fn}"
            icons.append({
                "id": f"cat_{fn.replace('.svg','')}",
                "name": f"{name} (Category)",
                "type": "category",
                "category": "Category",
                "categorySlug": "Category",
                "path": path,
                "tags": build_tags(name, name.replace(' ', '-'), None),
            })

    # ── Output as JS module ───────────────────────────────────────────────
    json_str = json.dumps(icons, ensure_ascii=False, separators=(',', ':'))
    js = f"// Auto-generated by generate-manifest.py — {len(icons)} icons\nconst ICONS_DATA = {json_str};\n"

    with open("icons-data.js", "w", encoding="utf-8") as f:
        f.write(js)

    print(f"✅  Generated icons-data.js with {len(icons)} icons")

    # Print summary
    by_type = {}
    for icon in icons:
        t = icon["type"]
        by_type[t] = by_type.get(t, 0) + 1
    for t, n in sorted(by_type.items()):
        print(f"   {t:10s}: {n}")

if __name__ == "__main__":
    main()
