import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

from jinja2 import ChainableUndefined, Environment, FileSystemLoader, select_autoescape
from weasyprint import HTML
from weasyprint.text.fonts import FontConfiguration

from prozorro.render.filters.address import format_full_address
from prozorro.render.filters.boolean import format_boolean_yes_no
from prozorro.render.filters.html_tag import html_tag
from prozorro.render.filters.date import format_date
from prozorro.render.filters.default import default
from prozorro.render.filters.int import format_int_text
from prozorro.render.filters.milestone import (
    format_milestone_code,
    format_milestone_duration,
    format_milestone_duration_type,
    format_milestone_title,
)
from prozorro.render.filters.price import (
    format_amount,
    format_amount_text,
    format_price,
)
from prozorro.render.filters.quantity import format_quantity

logger = logging.getLogger(__name__)


class ContractRenderer:
    """Renderer for contract documents using Jinja2 templates and WeasyPrint for PDF generation."""

    def __init__(self):
        # Get the templates directory path
        current_dir = Path(__file__).parent
        templates_dir = current_dir.parent / "templates" / "contract"

        # Initialize Jinja2 environment
        self.env = Environment(
            loader=FileSystemLoader(str(templates_dir)),
            autoescape=select_autoescape(["html", "xml"]),
            trim_blocks=True,
            lstrip_blocks=True,
            undefined=ChainableUndefined,
        )

        # Add custom filters
        self.env.filters["default"] = default
        self.env.filters["html_tag"] = html_tag
        self.env.filters["format_date"] = format_date
        self.env.filters["format_quantity"] = format_quantity
        self.env.filters["format_amount"] = format_amount
        self.env.filters["format_amount_text"] = format_amount_text
        self.env.filters["format_price"] = format_price
        self.env.filters["format_int_text"] = format_int_text
        self.env.filters["format_milestone_code"] = format_milestone_code
        self.env.filters["format_milestone_duration_type"] = format_milestone_duration_type
        self.env.filters["format_milestone_duration"] = format_milestone_duration
        self.env.filters["format_milestone_title"] = format_milestone_title
        self.env.filters["format_full_address"] = format_full_address
        self.env.filters["format_boolean_yes_no"] = format_boolean_yes_no

        # Configure fonts for better PDF rendering
        self.font_config = FontConfiguration()

        logger.info(f"ContractRenderer initialized with templates directory: {templates_dir}")

    def render_html(self, context: Dict[str, Any], template_name: str) -> str:
        """
        Render contract data to HTML using Jinja2 template.

        Args:
            context: Dictionary containing contract information under 'contract' key
            template_name: Name of the template file to use

        Returns:
            Rendered HTML string
        """
        try:
            template = self.env.get_template(template_name + ".html")

            # Add generation date to the context
            render_context = {**context, "generation_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

            html_content = template.render(**render_context)
            contract_id = context.get("contract", {}).get("id", "unknown")
            logger.info(f"Successfully rendered HTML for contract {contract_id}")
            return html_content

        except Exception as e:
            logger.error(f"Error rendering HTML template: {e}")
            raise

    def render_pdf(self, context: Dict[str, Any], template_name: str) -> bytes:
        """
        Render contract data to PDF using Jinja2 template and WeasyPrint.

        Args:
            context: Dictionary containing contract information under 'contract' key
            template_name: Name of the template file to use

        Returns:
            PDF content as bytes
        """
        try:
            # First render to HTML
            html_content = self.render_html(context, template_name)

            # Convert HTML to PDF using WeasyPrint
            html_doc = HTML(string=html_content)

            # Generate PDF
            pdf_content = html_doc.write_pdf(font_config=self.font_config, optimize_images=True)

            contract_id = context.get("contract", {}).get("id", "unknown")
            logger.info(f"Successfully generated PDF for contract {contract_id}")
            return pdf_content

        except Exception as e:
            logger.error(f"Error generating PDF: {e}")
            raise


# Global instance for reuse
contract_renderer = ContractRenderer()


def render_contract_html(context: Dict[str, Any], template_name: str) -> str:
    """Convenience function to render contract to HTML."""
    return contract_renderer.render_html(context, template_name)


def render_contract_pdf(context: Dict[str, Any], template_name: str) -> bytes:
    """Convenience function to render contract to PDF."""
    return contract_renderer.render_pdf(context, template_name)
