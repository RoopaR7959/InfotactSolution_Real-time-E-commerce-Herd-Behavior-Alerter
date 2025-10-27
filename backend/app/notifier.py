"""
Notification service for Slack and Email alerts
"""

import os
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

SLACK_WEBHOOK_URL = os.getenv('SLACK_WEBHOOK_URL', '')
SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
SMTP_USER = os.getenv('SMTP_USER', '')
SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
ALERT_EMAIL_TO = os.getenv('ALERT_EMAIL_TO', '')


class Notifier:
    """Handles external notifications (Slack, Email)"""
    
    def __init__(self):
        self.slack_enabled = bool(SLACK_WEBHOOK_URL and SLACK_WEBHOOK_URL.startswith('https://'))
        self.email_enabled = bool(SMTP_USER and SMTP_PASSWORD and ALERT_EMAIL_TO)
        
        logger.info(f"📧 Notifier initialized:")
        logger.info(f"   - Slack: {'✅ Enabled' if self.slack_enabled else '❌ Disabled'}")
        logger.info(f"   - Email: {'✅ Enabled' if self.email_enabled else '❌ Disabled'}")
    
    async def send_notifications(self, alert: dict):
        """Send notifications via all enabled channels"""
        tasks = []
        
        if self.slack_enabled:
            tasks.append(self._send_slack(alert))
        
        if self.email_enabled:
            tasks.append(self._send_email(alert))
        
        if not tasks:
            logger.debug("No notification channels enabled")
            return
        
        # Send all notifications concurrently
        import asyncio
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for result in results:
            if isinstance(result, Exception):
                logger.error(f"Notification error: {result}")
    
    async def _send_slack(self, alert: dict):
        """Send Slack notification"""
        try:
            product_id = alert.get('product_id', 'unknown')
            metrics = alert.get('metrics', {})
            severity = alert.get('severity', 'medium')
            message = alert.get('message', 'Alert triggered')
            
            # Emoji based on severity
            emoji = '🔥' if severity == 'high' else '⚠️'
            
            # Build Slack message
            slack_message = {
                "text": f"{emoji} Herd Behavior Alert",
                "blocks": [
                    {
                        "type": "header",
                        "text": {
                            "type": "plain_text",
                            "text": f"{emoji} Herd Behavior Detected!"
                        }
                    },
                    {
                        "type": "section",
                        "fields": [
                            {
                                "type": "mrkdwn",
                                "text": f"*Product:*\n{product_id}"
                            },
                            {
                                "type": "mrkdwn",
                                "text": f"*Severity:*\n{severity.upper()}"
                            },
                            {
                                "type": "mrkdwn",
                                "text": f"*Current Activity:*\n{metrics.get('current_count', 0)} events"
                            },
                            {
                                "type": "mrkdwn",
                                "text": f"*Z-Score:*\n{metrics.get('z_score', 0):.2f}"
                            }
                        ]
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"*Details:*\n{message}"
                        }
                    },
                    {
                        "type": "context",
                        "elements": [
                            {
                                "type": "mrkdwn",
                                "text": f"Baseline: {metrics.get('baseline_mean', 0):.1f} ± {metrics.get('baseline_std', 0):.1f} | Threshold: {metrics.get('threshold', 0)}"
                            }
                        ]
                    }
                ]
            }
            
            # Send to Slack
            response = requests.post(
                SLACK_WEBHOOK_URL,
                json=slack_message,
                timeout=5
            )
            
            if response.status_code == 200:
                logger.info(f"✅ Slack notification sent for {product_id}")
            else:
                logger.error(f"❌ Slack notification failed: {response.status_code}")
        
        except Exception as e:
            logger.error(f"❌ Error sending Slack notification: {e}")
            raise
    
    async def _send_email(self, alert: dict):
        """Send email notification"""
        try:
            product_id = alert.get('product_id', 'unknown')
            metrics = alert.get('metrics', {})
            severity = alert.get('severity', 'medium')
            message = alert.get('message', 'Alert triggered')
            product_info = alert.get('product_info', {})
            
            # Create email
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"🔥 Herd Behavior Alert: {product_id}"
            msg['From'] = SMTP_USER
            msg['To'] = ALERT_EMAIL_TO
            
            # Plain text version
            text = f"""
Herd Behavior Alert

Product: {product_id}
Severity: {severity.upper()}
Category: {product_info.get('category', 'unknown')}
Price: ${product_info.get('price', 0)}

Current Activity: {metrics.get('current_count', 0)} events
Baseline: {metrics.get('baseline_mean', 0):.1f} ± {metrics.get('baseline_std', 0):.1f}
Z-Score: {metrics.get('z_score', 0):.2f}
Threshold: {metrics.get('threshold', 0)}

Message: {message}

---
Herd Behavior Alerter System
            """
            
            # HTML version
            html = f"""
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; }}
        .header {{ background: #f56565; color: white; padding: 20px; }}
        .content {{ padding: 20px; }}
        .metric {{ display: inline-block; margin: 10px; padding: 10px; background: #f0f0f0; border-radius: 5px; }}
        .metric-label {{ font-weight: bold; color: #666; }}
        .metric-value {{ font-size: 1.5em; color: #333; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🔥 Herd Behavior Alert</h1>
    </div>
    <div class="content">
        <h2>Product: {product_id}</h2>
        <p><strong>Severity:</strong> <span style="color: {'#f56565' if severity == 'high' else '#ed8936'};">{severity.upper()}</span></p>
        <p><strong>Category:</strong> {product_info.get('category', 'unknown')}</p>
        <p><strong>Price:</strong> ${product_info.get('price', 0)}</p>
        
        <h3>Metrics</h3>
        <div class="metric">
            <div class="metric-label">Current Activity</div>
            <div class="metric-value">{metrics.get('current_count', 0)}</div>
        </div>
        <div class="metric">
            <div class="metric-label">Z-Score</div>
            <div class="metric-value">{metrics.get('z_score', 0):.2f}</div>
        </div>
        <div class="metric">
            <div class="metric-label">Baseline Mean</div>
            <div class="metric-value">{metrics.get('baseline_mean', 0):.1f}</div>
        </div>
        
        <h3>Details</h3>
        <p>{message}</p>
        
        <hr>
        <p style="color: #666; font-size: 0.9em;">Herd Behavior Alerter System</p>
    </div>
</body>
</html>
            """
            
            part1 = MIMEText(text, 'plain')
            part2 = MIMEText(html, 'html')
            
            msg.attach(part1)
            msg.attach(part2)
            
            # Send email
            import asyncio
            await asyncio.get_event_loop().run_in_executor(
                None,
                self._send_smtp,
                msg
            )
            
            logger.info(f"✅ Email notification sent for {product_id}")
        
        except Exception as e:
            logger.error(f"❌ Error sending email notification: {e}")
            raise
    
    def _send_smtp(self, msg):
        """Send email via SMTP (blocking)"""
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)
