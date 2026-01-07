"""Language detection and multilingual support utilities."""

from typing import Dict, Any
from langdetect import detect, LangDetectException
from config.settings import settings


def detect_language(text: str) -> str:
    """
    Detect the language of user input.

    Per spec (lines 216-250): Use langdetect library.

    Args:
        text: User message

    Returns:
        Language code (en, es, vi) or default language if detection fails
    """
    try:
        detected_lang = detect(text)

        # Map to supported languages
        supported = settings.supported_languages_list
        if detected_lang in supported:
            return detected_lang
        else:
            # Return default language for unsupported languages
            return settings.default_language

    except LangDetectException:
        # Detection failed, return default
        return settings.default_language


def get_crisis_resources(language: str = "en") -> str:
    """
    Get crisis resources message in the appropriate language.

    Per spec (lines 332-344): Provide multilingual crisis resources.

    Args:
        language: Language code

    Returns:
        Formatted crisis resources message
    """
    resources = {
        "en": """If you or someone you know is in crisis, please reach out immediately:

• National Suicide Prevention Lifeline: Call or text 988
• Crisis Text Line: Text HOME to 741741
• National Domestic Violence Hotline: 1-800-799-7233
• Childhelp National Child Abuse Hotline: 1-800-422-4453

For immediate danger, call 911.

I've also notified our staff, and someone will follow up with you soon.

Is there anything else I can help you with regarding the juvenile justice process?""",

        "es": """Si usted o alguien que conoce está en crisis, comuníquese de inmediato:

• Línea Nacional de Prevención del Suicidio: Llame o envíe un mensaje de texto al 988
• Línea de Texto en Crisis: Envíe HOME al 741741
• Línea Nacional de Violencia Doméstica: 1-800-799-7233
• Línea de Ayuda Nacional sobre Abuso Infantil: 1-800-422-4453

Para peligro inmediato, llame al 911.

También he notificado a nuestro personal, y alguien se comunicará con usted pronto.

¿Hay algo más en lo que pueda ayudarlo con respecto al proceso de justicia juvenil?""",

        "vi": """Nếu bạn hoặc người bạn biết đang gặp khủng hoảng, vui lòng liên hệ ngay:

• Đường Dây Phòng Chống Tự Tử Quốc Gia: Gọi hoặc nhắn tin 988
• Đường Dây Nhắn Tin Khủng Hoảng: Nhắn tin HOME đến 741741
• Đường Dây Bạo Lực Gia Đình Quốc Gia: 1-800-799-7233
• Đường Dây Lạm Dụng Trẻ Em Quốc Gia: 1-800-422-4453

Trong trường hợp khẩn cấp, gọi 911.

Tôi cũng đã thông báo cho nhân viên của chúng tôi và sẽ có người liên hệ với bạn sớm.

Tôi có thể giúp gì khác cho bạn về quy trình tư pháp vị thành niên không?"""
    }

    return resources.get(language, resources["en"])


def get_boundary_message(language: str = "en") -> str:
    """
    Get legal advice boundary message in the appropriate language.

    Per spec (lines 362-380): Politely decline legal advice, refer to attorney.

    Args:
        language: Language code

    Returns:
        Formatted boundary reinforcement message
    """
    messages = {
        "en": """I understand you have important questions about your case. However, I can only provide general information about the juvenile justice process. I can't give legal advice or tell you what to do in your specific situation.

For legal advice, please contact:
• Your attorney (if you have one)
• Public Defender's Office
• Legal Aid services

I can help with:
• General information about court processes
• Your rights as a parent/victim
• Available resources and programs
• What to expect at hearings

What general information can I help you with?""",

        "es": """Entiendo que tiene preguntas importantes sobre su caso. Sin embargo, solo puedo proporcionar información general sobre el proceso de justicia juvenil. No puedo dar asesoramiento legal ni decirle qué hacer en su situación específica.

Para asesoramiento legal, comuníquese con:
• Su abogado (si tiene uno)
• Oficina del Defensor Público
• Servicios de Asistencia Legal

Puedo ayudar con:
• Información general sobre procesos judiciales
• Sus derechos como padre/víctima
• Recursos y programas disponibles
• Qué esperar en las audiencias

¿Con qué información general puedo ayudarlo?""",

        "vi": """Tôi hiểu bạn có những câu hỏi quan trọng về vụ án của mình. Tuy nhiên, tôi chỉ có thể cung cấp thông tin chung về quy trình tư pháp vị thành niên. Tôi không thể đưa ra lời khuyên pháp lý hoặc cho bạn biết phải làm gì trong tình huống cụ thể của bạn.

Để được tư vấn pháp lý, vui lòng liên hệ:
• Luật sư của bạn (nếu có)
• Văn Phòng Bào Chữa Công
• Dịch vụ Hỗ Trợ Pháp Lý

Tôi có thể giúp với:
• Thông tin chung về quy trình tòa án
• Quyền của bạn với tư cách là phụ huynh/nạn nhân
• Các chương trình và nguồn lực có sẵn
• Những gì mong đợi tại phiên điều trần

Tôi có thể giúp bạn thông tin chung nào?"""
    }

    return messages.get(language, messages["en"])


def get_escalation_message(language: str = "en") -> str:
    """
    Get escalation message for out-of-scope questions.

    Per spec (lines 396-409): Route to human staff with expected response time.

    Args:
        language: Language code

    Returns:
        Formatted escalation message
    """
    messages = {
        "en": """Thank you for your question. This requires information specific to your case, which I don't have access to.

I've notified our staff, and someone will follow up with you within 1 business day.

If you'd like, you can also contact us directly:
• Phone: (555) 123-4567
• Email: familysupport@jjsystem.org
• Office hours: Monday-Friday, 8:00 AM - 5:00 PM

In the meantime, is there general information I can help you with?""",

        "es": """Gracias por su pregunta. Esto requiere información específica de su caso, a la cual no tengo acceso.

He notificado a nuestro personal, y alguien se comunicará con usted dentro de 1 día hábil.

Si lo desea, también puede contactarnos directamente:
• Teléfono: (555) 123-4567
• Correo electrónico: familysupport@jjsystem.org
• Horario de oficina: Lunes a viernes, 8:00 AM - 5:00 PM

Mientras tanto, ¿hay información general con la que pueda ayudarlo?""",

        "vi": """Cảm ơn câu hỏi của bạn. Điều này yêu cầu thông tin cụ thể về trường hợp của bạn mà tôi không có quyền truy cập.

Tôi đã thông báo cho nhân viên của chúng tôi và sẽ có người liên hệ với bạn trong vòng 1 ngày làm việc.

Nếu muốn, bạn cũng có thể liên hệ trực tiếp với chúng tôi:
• Điện thoại: (555) 123-4567
• Email: familysupport@jjsystem.org
• Giờ làm việc: Thứ Hai - Thứ Sáu, 8:00 AM - 5:00 PM

Trong thời gian chờ đợi, tôi có thể giúp bạn thông tin chung nào không?"""
    }

    return messages.get(language, messages["en"])
