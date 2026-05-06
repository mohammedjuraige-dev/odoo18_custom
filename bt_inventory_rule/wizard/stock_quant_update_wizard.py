from markupsafe import Markup
from odoo import models, fields, api
from odoo.exceptions import UserError


class InventoryUpdateWizard(models.TransientModel):
    _name = "inventory.update.wizard"
    _description = "inventory update Rule Override Wizard"

    override_reason = fields.Text(string="Override Reason", required=True)
    order_id = fields.Many2one('stock.quant', string="Order", required=True, readonly=True)
    warning_message = fields.Text(string="Violations", readonly=True)

    def action_confirm_override(self):
        for order in self:

            order.order_id.write({
                'override_reason': order.override_reason,
                'rule_violated': False,
            })


            order.order_id.product_id.message_post(
                 body=Markup(
                    "<p><b>Product Quantity updated with rule violation override</b><br/>"
                    f"<b>Approved by:</b> {order.env.user.name}<br/>"
                    f"<b>Reason:</b> {order.override_reason}<br/>"
                    "<p><b>Quantity updated from inventory adjustments</b></p>"
                    f"<b>Violations:</b><br/>"
                    f"{order.warning_message.replace('\n', '<br/>')}"
                    + "</p>"
                ),
                subtype_xmlid="mail.mt_note",
            )


            return order.order_id.with_context(skip_rule_check=True).action_apply_inventory()



