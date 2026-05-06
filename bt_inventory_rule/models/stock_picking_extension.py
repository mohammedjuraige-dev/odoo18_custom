from markupsafe import Markup

from odoo import models, fields, api
from odoo.exceptions import UserError



class StockPickingExtension(models.Model):
    _inherit = "stock.picking"

    rule_violated = fields.Boolean(string="Rule Violated")
    override_reason = fields.Text(string="Override Reason", tracking=True,store=True)

    def button_validate(self):
        """Button check for rule violation and post log message"""
        if self.env.context.get('skip_rule_check'):
            return super().button_validate()

        for order in self:
            order.rule_violated = False
            violation_messages = []

            rules = self.env['operation.rules'].search([
                    ('module', '=', 'inventory'),
                    ('state', '=', 'running')
                ])

            if rules:
                for line in order.move_ids:
                    for rule in rules:
                        if rule.product_ids or rule.category_ids:
                            if not (
                                    (rule.product_ids and line.product_id in rule.product_ids)
                                    or
                                    (rule.category_ids and line.product_id.categ_id in rule.category_ids)
                            ):
                                continue

                        if rule.max_transfer_quantity and line.product_uom_qty > rule.max_transfer_quantity:
                            violation_messages.append(
                                f"Rule '{rule.name}': Internal transfer Quantity {line.product_uom_qty} is above maximum {rule.max_transfer_quantity} for {line.product_id.display_name}."
                            )
                        if rule.max_unit_cost and line.purchase_line_id.price_unit > rule.max_unit_cost:
                            violation_messages.append(
                                f"Rule '{rule.name}': Max unit cost {line.purchase_line_id.price_unit} is above maximum {rule.max_unit_cost} for {line.product_id.display_name}."
                            )


            if violation_messages:
                order.rule_violated = True
                joined_violations = "\n".join(violation_messages)

                if not self.env.user.has_group("bt_operation_rules.group_operation_rules_manager"):
                    raise UserError(f"Rule Violation:\n{joined_violations}")

                return {
                    'type': 'ir.actions.act_window',
                    'name': 'Confirm Override',
                    'res_model': 'inventory.order.wizard',
                    'view_mode': 'form',
                    'view_id': self.env.ref('bt_inventory_rule.view_inventory_order_wizard_form').id,
                    'target': 'new',
                    'context': {
                        'default_order_id': order.id,
                        'default_warning_message': joined_violations
                    }
                }


            # Normal confirmation message
            order.message_post(
                body="Order confirmed (No rules violated).",
                subtype_xmlid="mail.mt_note",
            )

        return super().button_validate()

