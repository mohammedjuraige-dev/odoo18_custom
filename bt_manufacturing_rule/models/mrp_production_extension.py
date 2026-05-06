from markupsafe import Markup

from odoo import models, fields
from odoo.exceptions import UserError


class ManufactureExtension(models.Model):
    _inherit = 'mrp.production'

    rule_violated = fields.Boolean(string='Rule Violated')
    override_reason = fields.Text(string='Override Reason', tracking=True,store=True)
    estimated_manufacturing_cost = fields.Float(string="estimated Manufacturing Cost")

    def action_confirm(self):
        if self.env.context.get('skip_rule_check'):
            return super().action_confirm()

        for order in self:
            order.rule_violated = False
            violation_messages = []

            total_component_cost = sum(move.product_uom_qty * move.product_id.standard_price
                                       for move in order.move_raw_ids)

            order.estimated_manufacturing_cost = total_component_cost

            rules = self.env['operation.rules'].search([
                ('module', '=', 'manufacturing'),
                ('state', '=', 'running')
            ])
            if rules:
                rule_name = rules.mapped('name')
                for rule in rules:
                    if rule.product_ids or rule.category_ids:
                        if not (
                                (rule.product_ids and order.product_id in rule.product_ids)
                                or
                                (rule.category_ids and order.product_id.categ_id in rule.category_ids)
                        ):
                            continue

                    if rule.manufacturing_cost and order.estimated_manufacturing_cost > rule.manufacturing_cost:
                        violation_messages.append(
                            f"Rule '{rule.name}': Cost {order.estimated_manufacturing_cost} is above maximum {rule.manufacturing_cost} for {order.product_id.display_name}."
                        )

                    if violation_messages:
                        violation_messages.append(f"Rules Applied:{", ".join(rule_name)}")
                        order.rule_violated = True
                        joined_violations = "\n".join(violation_messages)

                        if not self.env.user.has_group("bt_operation_rules.group_operation_rules_manager"):
                            raise UserError(f"Rule Violation:\n{joined_violations}")

                        return {
                            'type': 'ir.actions.act_window',
                            'name': 'Confirm Override',
                            'res_model': 'manufacturing.order.wizard',
                            'view_mode': 'form',
                            'view_id': self.env.ref('bt_manufacturing_rule.view_manufacturing_order_wizard_form').id,
                            'target': 'new',
                            'context': {
                                'default_order_id': order.id,
                                'default_warning_message': joined_violations
                            }
                        }

                        # Normal confirmation message
                    order.message_post(
                        body=Markup("Order confirmed (No rules violated).<br/>Rules applied:"
                                    f"{", ".join(rule_name)}"),
                        subtype_xmlid="mail.mt_note",
                    )

        return super().action_confirm()
