from markupsafe import Markup
from odoo import models, fields, api
from odoo.exceptions import UserError


class SaleOrderWizard(models.TransientModel):
    _name = "sale.order.wizard"
    _description = "Sale Order Rule Override Wizard"

    override_reason = fields.Text(string="Override Reason", required=True)
    order_id = fields.Many2one('sale.order', string="Order", required=True, readonly=True)
    warning_message = fields.Text(string="Violations", readonly=True)

    # def action_confirm_override(self):
    #     # for order in self:
    #     #     order.order_id.write({
    #     #         'override_reason': order.override_reason,
    #     #         'rule_violated': False,
    #     #     })
    #
    #
    #         order.order_id.message_post(
    #              body=Markup(
    #                 "<p><b>Order confirmed with rule violation override</b><br/>"
    #                 f"<b>Approved by:</b> {order.env.user.name}<br/>"
    #                 f"<b>Reason:</b> {order.override_reason}<br/>"
    #                 f"<b>Violations:</b><br/>"
    #                 f"{order.warning_message.replace('\n', '<br/>')}"
    #                 + "</p>"
    #             ),
    #             subtype_xmlid="mail.mt_note",
    #         )
    #
    #
    #         return order.order_id.with_context(skip_rule_check=True).action_confirm()

    def action_confirm_override(self):
        self.ensure_one()
        self.order_id.write(
            {
                'override_reason': self.override_reason,
                'rule_violated': False,
            }
        )

        self.order_id.message_post(
                     body=Markup(
                        "<p><b>Order confirmed with rule violation override</b><br/>"
                        f"<b>Approved by:</b> {self.env.user.name}<br/>"
                        f"<b>Reason:</b> {self.override_reason}<br/>"
                        f"<b>Violations:</b><br/>"
                        f"{self.warning_message.replace('\n', '<br/>')}"
                        + "</p>"
                    ),
                    subtype_xmlid="mail.mt_note",
                )


        return self.order_id.with_context(skip_rule_check=True).action_confirm()


