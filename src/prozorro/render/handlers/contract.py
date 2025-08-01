import logging
from enum import Enum
from typing import Union

from aiohttp import web
from aiohttp_pydantic import PydanticView
from aiohttp_pydantic.oas.typing import r200, r400, r404
from pydantic import Field

from prozorro.render.render.contract import render_contract_html, render_contract_pdf
from prozorro.render.serialization import json_response
from prozorro.render.utils.api import (
    get_template_name,
)
from prozorro.render.utils.contract import (
    generate_contract_template_context,
    generate_contract_template_filename,
)

logger = logging.getLogger(__name__)


class RenderFormat(str, Enum):
    HTML = "html"
    PDF = "pdf"


class ContractView(PydanticView):
    async def get(
        self,
        url: str = Field(None, description="URL to fetch contract data from"),
        template: str = Field(None, description="Template to use for rendering the contract"),
        format: RenderFormat = Field(default=RenderFormat.HTML, description="Rendering format of the contract"),
    ) -> Union[r200, r400, r404]:
        """
        Render a contract

        Tags: Contract
        """
        # Generate context using the utility function
        try:
            context = await generate_contract_template_context(url)
        except ValueError as e:
            return json_response({"error": str(e)}, status=400)

        # Get template name
        try:
            template_name = get_template_name(
                template=template,
                contract_data=context["contract"],
            )
        except ValueError as e:
            return json_response({"error": str(e)}, status=400)

        if format == RenderFormat.PDF:
            # Return PDF response
            pdf_content = render_contract_pdf(context, template_name)
            pdf_filename = generate_contract_template_filename(context["contract"].get("contractID"), template_name)
            return web.Response(
                body=pdf_content,
                content_type="application/pdf",
                headers={"Content-Disposition": f"attachment; filename={pdf_filename}.pdf"},
            )

        else:
            # Default: return HTML response
            html_content = render_contract_html(context, template_name)
            return web.Response(text=html_content, content_type="text/html", charset="utf-8")
