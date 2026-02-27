#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A股+美股概念板块行情邮件发送程序（安全版本）
从环境变量读取敏感信息，不硬编码在代码中
"""

import os  # 新增：用于读取环境变量
import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import pytz


# ==================== 安全配置（从环境变量读取）====================

def get_email_config():
    """
    从环境变量获取邮箱配置
    本地测试时如果没有环境变量，使用默认值（但上传前必须清空！）
    """
    return {
        'sender_email': os.environ.get('EMAIL_USER', ''),  # 从环境变量读取
        'sender_password': os.environ.get('EMAIL_PASS', ''),  # 从环境变量读取
        'receiver_email': os.environ.get('EMAIL_TO', ''),  # 从环境变量读取
        'smtp_server': 'smtp.qq.com',
        'smtp_port': 465
    }


# ==================== 美股概念板块定义（保持不变）====================

US_CONCEPT_SECTORS = {
    '人工智能与大数据': {
        'symbols': ['BOTZ', 'ARKQ', 'ROBT', 'IRBO'],
        'weight': [0.4, 0.3, 0.15, 0.15],
        'desc': 'AI芯片、算法、机器人'
    },
    '云计算与SaaS': {
        'symbols': ['SKYY', 'WCLD', 'IGV'],
        'weight': [0.4, 0.3, 0.3],
        'desc': '云基础设施、企业软件'
    },
    '半导体与芯片': {
        'symbols': ['SOXX', 'SMH', 'PSI'],
        'weight': [0.4, 0.35, 0.25],
        'desc': '芯片设计、制造、设备'
    },
    '网络安全': {
        'symbols': ['CIBR', 'HACK', 'BUG'],
        'weight': [0.4, 0.35, 0.25],
        'desc': '防火墙、加密、云安全'
    },
    '金融科技': {
        'symbols': ['FINX', 'ARKF', 'IPAY'],
        'weight': [0.4, 0.35, 0.25],
        'desc': '数字支付、区块链金融'
    },
    '新能源汽车': {
        'symbols': ['DRIV', 'IDRV', 'KARS'],
        'weight': [0.4, 0.3, 0.3],
        'desc': '电动车、电池、自动驾驶'
    },
    '清洁能源': {
        'symbols': ['ICLN', 'QCLN', 'PBW', 'TAN'],
        'weight': [0.3, 0.25, 0.25, 0.2],
        'desc': '太阳能、风能、氢能'
    },
    '锂电池与储能': {
        'symbols': ['LIT', 'BATT', 'REMX'],
        'weight': [0.4, 0.35, 0.25],
        'desc': '锂电池、储能系统'
    },
    '创新药与生物科技': {
        'symbols': ['XBI', 'IBB', 'ARKG'],
        'weight': [0.4, 0.35, 0.25],
        'desc': '基因编辑、细胞治疗'
    },
    '医疗器械': {
        'symbols': ['XHE', 'IHI'],
        'weight': [0.5, 0.5],
        'desc': '诊断设备、手术机器人'
    },
    '电商与新零售': {
        'symbols': ['EBIZ', 'IBUY', 'XRT'],
        'weight': [0.4, 0.35, 0.25],
        'desc': '电商平台、直播带货'
    },
    '社交媒体与元宇宙': {
        'symbols': ['SOCL', 'META', 'VR'],
        'weight': [0.4, 0.35, 0.25],
        'desc': '社交平台、虚拟世界'
    },
    '流媒体与娱乐': {
        'symbols': ['SUBZ', 'ENT'],
        'weight': [0.6, 0.4],
        'desc': '视频流媒体、游戏'
    },
    '航空航天与国防': {
        'symbols': ['ITA', 'XAR', 'PPA'],
        'weight': [0.4, 0.3, 0.3],
        'desc': '飞机制造、卫星、军工'
    },
    '机器人与自动化': {
        'symbols': ['ROBO', 'BOTZ', 'AUTN'],
        'weight': [0.4, 0.35, 0.25],
        'desc': '工业机器人、自动化'
    },
    '加密货币与区块链': {
        'symbols': ['BITO', 'BITQ', 'BLCN'],
        'weight': [0.4, 0.3, 0.3],
        'desc': '比特币、区块链应用'
    },
    '稀土与战略金属': {
        'symbols': ['REMX', 'PICK', 'XME'],
        'weight': [0.4, 0.3, 0.3],
        'desc': '稀土、锂、钴、镍'
    },
    '数据中心与数字地产': {
        'symbols': ['VPN', 'SRVR'],
        'weight': [0.6, 0.4],
        'desc': 'IDC、通信塔、数字REITs'
    }
}


# ==================== 数据获取类（保持不变）====================

class StockDataFetcher:
    """股票数据获取"""

    def __init__(self):
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def get_a_stock_sectors(self):
        """获取A股概念板块涨跌数据"""
        try:
            url = "http://31.push2.eastmoney.com/api/qt/clist/get"
            params = {
                'pn': 1, 'pz': 100,
                'po': 1, 'np': 1,
                'fltt': 2, 'invt': 2,
                'fid': 'f3',
                'fs': 'm:90+t:2',
                'fields': 'f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f12,f13,f14,f15,f16,f17,f18,f20,f21,f23,f24,f25,f26,f22,f33,f11,f62,f128,f136,f115,f152,f124,f107,f104,f105,f140,f141,f207,f208,f209,f222',
                '_': int(datetime.now().timestamp() * 1000)
            }

            response = self.session.get(url, params=params, headers=self.headers, timeout=10)
            data = response.json()

            sectors = []
            if data.get('data') and data['data'].get('diff'):
                for item in data['data']['diff']:
                    sector = {
                        'name': item.get('f14', ''),
                        'code': item.get('f12', ''),
                        'change_pct': round(item.get('f3', 0) / 100, 2) if item.get('f3') else 0,
                        'current_price': item.get('f2', 0),
                        'volume': item.get('f5', 0)
                    }
                    sectors.append(sector)

            rising = sorted(sectors, key=lambda x: x['change_pct'], reverse=True)[:10]
            falling = sorted(sectors, key=lambda x: x['change_pct'])[:10]

            return {'rising': rising, 'falling': falling}

        except Exception as e:
            print(f"获取A股板块数据失败: {e}")
            return None

    def get_us_concept_sectors(self):
        """获取美股概念板块数据"""
        try:
            concept_data = []

            for concept_name, config in US_CONCEPT_SECTORS.items():
                symbols = config['symbols']
                weights = config['weight']

                weighted_change = 0
                total_weight = 0
                valid_count = 0

                for symbol, weight in zip(symbols, weights):
                    try:
                        change_pct = self._get_etf_change(symbol)
                        if change_pct is not None:
                            weighted_change += change_pct * weight
                            total_weight += weight
                            valid_count += 1
                    except:
                        continue

                if valid_count > 0 and total_weight > 0:
                    avg_change = round(weighted_change / total_weight, 2)
                    concept_data.append({
                        'name': concept_name,
                        'change_pct': avg_change,
                        'desc': config['desc'],
                        'etf_count': valid_count
                    })

            rising = sorted(concept_data, key=lambda x: x['change_pct'], reverse=True)[:10]
            falling = sorted(concept_data, key=lambda x: x['change_pct'])[:10]

            return {'rising': rising, 'falling': falling}

        except Exception as e:
            print(f"获取美股概念板块数据失败: {e}")
            return None

    def _get_etf_change(self, symbol):
        """获取单个ETF的涨跌幅"""
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            response = self.session.get(url, headers=self.headers, timeout=5)
            data = response.json()

            if data.get('chart') and data['chart'].get('result'):
                result = data['chart']['result'][0]
                meta = result['meta']

                prev_close = meta.get('previousClose', 0)
                current = meta.get('regularMarketPrice', 0)

                if prev_close and current:
                    return round((current - prev_close) / prev_close * 100, 2)
            return None

        except:
            return None


# ==================== 邮件发送类（保持不变）====================

class EmailSender:
    """邮件发送"""

    def __init__(self, config):
        self.config = config

    def send(self, subject, html_content):
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.config['sender_email']
            msg['To'] = self.config['receiver_email']
            msg.attach(MIMEText(html_content, 'html', 'utf-8'))

            server = smtplib.SMTP_SSL(self.config['smtp_server'], self.config['smtp_port'])
            server.login(self.config['sender_email'], self.config['sender_password'])
            server.sendmail(
                self.config['sender_email'],
                self.config['receiver_email'],
                msg.as_string()
            )
            server.quit()

            print(f"✅ 邮件发送成功！")
            return True

        except Exception as e:
            print(f"❌ 邮件发送失败: {e}")
            return False


# ==================== 报告生成器（保持不变）====================

class ReportGenerator:
    """HTML报告生成"""

    @staticmethod
    def generate(a_data, us_data, report_time):
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; 
                       background: #f5f7fa; margin: 0; padding: 20px; }}
                .container {{ max-width: 900px; margin: 0 auto; background: white; 
                             border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); overflow: hidden; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                          color: white; padding: 30px; text-align: center; }}
                .header h1 {{ margin: 0; font-size: 28px; }}
                .header .time {{ margin-top: 10px; opacity: 0.9; font-size: 14px; }}
                .content {{ padding: 30px; }}
                .section {{ margin-bottom: 40px; }}
                .section-title {{ font-size: 20px; color: #333; margin-bottom: 20px; 
                                padding-bottom: 10px; border-bottom: 2px solid #e0e0e0; 
                                display: flex; align-items: center; }}
                .section-title .flag {{ font-size: 24px; margin-right: 10px; }}
                .subsection {{ margin-bottom: 25px; }}
                .subsection h4 {{ color: #666; margin-bottom: 12px; font-size: 16px; }}
                table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
                th {{ background: #f8f9fa; padding: 12px; text-align: left; 
                     font-weight: 600; color: #555; border-bottom: 2px solid #e0e0e0; }}
                td {{ padding: 12px; border-bottom: 1px solid #eee; }}
                tr:hover {{ background: #f8f9fa; }}
                .rank {{ width: 50px; text-align: center; font-weight: bold; color: #999; }}
                .name {{ font-weight: 500; color: #333; }}
                .desc {{ font-size: 12px; color: #999; margin-top: 2px; }}
                .change {{ font-weight: bold; text-align: right; }}
                .rising {{ color: #ff4757; }}
                .falling {{ color: #2ed573; }}
                .footer {{ text-align: center; padding: 20px; color: #999; font-size: 12px; 
                          background: #f8f9fa; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📊 全球概念板块行情快报</h1>
                    <div class="time">{report_time}</div>
                </div>
                <div class="content">
        """

        if a_data:
            html += ReportGenerator._generate_a_stock_section(a_data)

        if us_data:
            html += ReportGenerator._generate_us_stock_section(us_data)

        html += """
                </div>
                <div class="footer">
                    本邮件由自动程序发送，仅供参考，不构成投资建议
                </div>
            </div>
        </body>
        </html>
        """
        return html

    @staticmethod
    def _generate_a_stock_section(data):
        html = """
            <div class="section">
                <div class="section-title"><span class="flag">🇨🇳</span>A股概念板块</div>
        """

        html += """
                <div class="subsection">
                    <h4>🔥 涨幅前十</h4>
                    <table>
                        <tr><th class="rank">排名</th><th>板块名称</th><th>当前点数</th><th class="change">涨跌幅</th></tr>
        """
        for i, item in enumerate(data['rising'], 1):
            html += f"""
                        <tr>
                            <td class="rank">{i}</td>
                            <td class="name">{item['name']}</td>
                            <td>{item['current_price']}</td>
                            <td class="change rising">+{item['change_pct']}%</td>
                        </tr>
            """
        html += "</table></div>"

        html += """
                <div class="subsection">
                    <h4>❄️ 跌幅前十</h4>
                    <table>
                        <tr><th class="rank">排名</th><th>板块名称</th><th>当前点数</th><th class="change">涨跌幅</th></tr>
        """
        for i, item in enumerate(data['falling'], 1):
            html += f"""
                        <tr>
                            <td class="rank">{i}</td>
                            <td class="name">{item['name']}</td>
                            <td>{item['current_price']}</td>
                            <td class="change falling">{item['change_pct']}%</td>
                        </tr>
            """
        html += "</table></div></div>"

        return html

    @staticmethod
    def _generate_us_stock_section(data):
        html = """
            <div class="section">
                <div class="section-title"><span class="flag">🇺🇸</span>美股概念板块</div>
        """

        html += """
                <div class="subsection">
                    <h4>🔥 涨幅前十</h4>
                    <table>
                        <tr><th class="rank">排名</th><th>概念板块</th><th class="change">涨跌幅</th></tr>
        """
        for i, item in enumerate(data['rising'], 1):
            html += f"""
                        <tr>
                            <td class="rank">{i}</td>
                            <td class="name">
                                {item['name']}
                                <div class="desc">{item['desc']}</div>
                            </td>
                            <td class="change rising">+{item['change_pct']}%</td>
                        </tr>
            """
        html += "</table></div>"

        html += """
                <div class="subsection">
                    <h4>❄️ 跌幅前十</h4>
                    <table>
                        <tr><th class="rank">排名</th><th>概念板块</th><th class="change">涨跌幅</th></tr>
        """
        for i, item in enumerate(data['falling'], 1):
            html += f"""
                        <tr>
                            <td class="rank">{i}</td>
                            <td class="name">
                                {item['name']}
                                <div class="desc">{item['desc']}</div>
                            </td>
                            <td class="change falling">{item['change_pct']}%</td>
                        </tr>
            """
        html += "</table></div></div>"

        return html


# ==================== 主程序（修改：动态获取配置）====================

def main():
    """主执行函数"""
    print(f"🚀 开始执行行情获取任务 - {datetime.now()}")

    # 获取配置（从环境变量）
    email_config = get_email_config()

    # 检查配置是否完整
    if not all([email_config['sender_email'], email_config['sender_password'], email_config['receiver_email']]):
        print("❌ 错误：邮箱配置不完整，请检查环境变量 EMAIL_USER, EMAIL_PASS, EMAIL_TO")
        return False

    # 初始化
    fetcher = StockDataFetcher()
    sender = EmailSender(email_config)

    # 获取数据
    print("📈 获取A股概念板块...")
    a_data = fetcher.get_a_stock_sectors()

    print("📈 获取美股概念板块...")
    us_data = fetcher.get_us_concept_sectors()

    # 生成报告
    beijing_tz = pytz.timezone('Asia/Shanghai')
    report_time = datetime.now(beijing_tz).strftime('%Y年%m月%d日 %H:%M:%S')

    subject = f"📊 全球概念板块行情 {datetime.now(beijing_tz).strftime('%m/%d %H:%M')}"
    html = ReportGenerator.generate(a_data, us_data, report_time)

    # 发送邮件
    success = sender.send(subject, html)

    if success:
        print("✅ 任务完成")
    else:
        print("❌ 任务失败")

    return success


if __name__ == '__main__':
    main()