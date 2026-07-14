"""
Windows Notification Module - Shows Windows Toast notifications.
Notifies user when news collection is complete.
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


def show_notification(title: str, message: str, duration: int = 10) -> bool:
    """
    Show a Windows Toast notification.
    Returns True if notification was shown successfully.
    """
    try:
        from win10toast_click import ToastNotifier
        toaster = ToastNotifier()
        toaster.show_toast(
            title=title,
            msg=message,
            duration=duration,
            threaded=True
        )
        logger.info(f"[Notify] Notification shown: {title}")
        return True
    except ImportError:
        logger.warning("[Notify] win10toast_click not installed, using fallback")
        return _fallback_notify(title, message)
    except Exception as e:
        logger.error(f"[Notify] Failed to show notification: {e}")
        return _fallback_notify(title, message)


def _fallback_notify(title: str, message: str) -> bool:
    """Fallback notification using PowerShell."""
    try:
        import subprocess
        ps_script = f'''
        [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
        [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null

        $template = @"
        <toast>
            <visual>
                <binding template="ToastGeneric">
                    <text>{title}</text>
                    <text>{message}</text>
                </binding>
            </visual>
        </toast>
"@

        $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
        $xml.LoadXml($template)
        $toast = [Windows.UI.Notifications.ToastNotification]::new($xml)
        [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("AI News").Show($toast)
        '''
        subprocess.run(["powershell", "-Command", ps_script], capture_output=True, timeout=10)
        logger.info(f"[Notify] Fallback notification shown: {title}")
        return True
    except Exception as e:
        logger.error(f"[Notify] Fallback notification failed: {e}")
        return False


def notify_collection_complete(total: int, category_stats: dict = None) -> bool:
    """Show notification for completed news collection."""
    title = "📰 AI 新闻已更新"
    message = f"共采集 {total} 条新闻"

    if category_stats:
        top_cats = sorted(category_stats.items(), key=lambda x: x[1], reverse=True)[:3]
        cat_info = " | ".join([f"{k}: {v}条" for k, v in top_cats if v > 0])
        if cat_info:
            message += f"\n{cat_info}"

    return show_notification(title, message)


def notify_error(error_msg: str) -> bool:
    """Show notification for errors."""
    title = "❌ AI 新闻采集失败"
    message = f"错误: {error_msg[:100]}"
    return show_notification(title, message)
