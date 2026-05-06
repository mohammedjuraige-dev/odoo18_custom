from markupsafe import Markup

from odoo import models, api, fields
from odoo.exceptions import UserError


class StockQuantExtension(models.Model):
    _inherit = "stock.quant"

    rule_violated = fields.Boolean(string="Rule Violated")
    override_reason = fields.Text(string="Override Reason", tracking=True)

    def action_apply_inventory(self):
        """Physical inventory adjustment override fn to check product cost rule violation"""

        if self.env.context.get('skip_rule_check'):
            return super().action_apply_inventory()

        for order in self:
            order.rule_violated = False
            violation_messages = []
            rules = self.env['operation.rules'].search([
                ('module', '=', 'inventory'),
                ('state', '=', 'running')
            ])

            if rules:
                for rule in rules:
                    if rule.product_ids or rule.category_ids:
                        if not (
                                (rule.product_ids and order.product_id in rule.product_ids)
                                or
                                (rule.category_ids and order.product_id.categ_id in rule.category_ids)
                        ):
                            continue

                    if rule.max_unit_cost and order.product_id.standard_price > rule.max_unit_cost:
                        violation_messages.append(
                            f"Rule '{rule.name}': Max unit cost {order.product_id.standard_price} is above maximum {rule.max_unit_cost} for {order.product_id.display_name}."
                        )

            if violation_messages:
                order.rule_violated = True
                joined_violations = "\n".join(violation_messages)

                if not self.env.user.has_group("bt_operation_rules.group_operation_rules_manager"):
                    raise UserError(f"Rule Violation:\n{joined_violations}")

                return {
                    'type': 'ir.actions.act_window',
                    'name': 'Confirm Override',
                    'res_model': 'inventory.update.wizard',
                    'view_mode': 'form',
                    'view_id': self.env.ref('bt_inventory_rule.view_inventory_order_wizard_form').id,
                    'target': 'new',
                    'context': {
                        'default_order_id': order.id,
                        'default_warning_message': joined_violations
                    }
                }

            # Normal confirmation message
            order.product_id.message_post(
                body="Product Quantity updated in stock (No rules violated).",
                subtype_xmlid="mail.mt_note",
            )

        return super().action_apply_inventory()

    @api.onchange('inventory_quantity_auto_apply')
    def on_hand_checker(self):
        """Runs when on hand quantity of product is changed to check rule violation"""
        for order in self:

            order.rule_violated = False
            violation_messages = []
            rules = self.env['operation.rules'].search([
                ('module', '=', 'inventory'),
                ('state', '=', 'running')
            ])

            if rules:
                for rule in rules:
                    if rule.product_ids or rule.category_ids:
                        if not (
                                (rule.product_ids and order.product_id in rule.product_ids)
                                or
                                (rule.category_ids and order.product_id.categ_id in rule.category_ids)
                        ):
                            continue

                    if rule.max_unit_cost and order.product_id.standard_price > rule.max_unit_cost:
                        violation_messages.append(
                            f"Rule '{rule.name}': Max unit cost {order.product_id.standard_price} is above maximum {rule.max_unit_cost} for {order.product_id.display_name}."
                        )

            if violation_messages:
                order.rule_violated = True
                joined_violations = "\n".join(violation_messages)

                if not self.env.user.has_group("bt_operation_rules.group_operation_rules_manager"):
                    raise UserError(f"Rule Violation:\n{joined_violations}")

                # Normal confirmation message
            order.product_id.message_post(
                body=Markup(
                    "<p><b>Product Quantity updated with rule violation </b><br/>"
                    f"<b>Approved by:</b> {order.env.user.name}<br/>"
                    "<p><b>Quantity updated from product form</b></p>"
                    f"<b>Violations:</b><br/>"
                    f"{joined_violations.replace('\n', '<br/>')}"
                    + "</p>"
                ),
                subtype_xmlid="mail.mt_note",
            )
