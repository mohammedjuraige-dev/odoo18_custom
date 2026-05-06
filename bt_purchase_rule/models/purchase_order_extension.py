from markupsafe import Markup

from odoo import models, fields
from odoo.exceptions import UserError


class PurchaseOrderExtension(models.Model):
    _inherit = "purchase.order"

    rule_violated = fields.Boolean(default=False, string="Rule Violated")
    override_reason = fields.Text(string="Override Reason", tracking=True, store=True)

    # def button_confirm(self):
    #     if self.env.context.get('skip_rule_check'):
    #         return super().button_confirm()
    #
    #     for order in self:
    #         order.rule_violated = False
    #         violation_messages = []
    #
    #         rules = self.env['operation.rules'].search([
    #             ('module', '=', 'purchase'),
    #             ('state', '=', 'running')
    #         ])
    #
    #         if rules:
    #             for line in order.order_line:
    #                 for rule in rules:
    #                     if rule.product_ids or rule.category_ids:
    #                         if not (
    #                                 (rule.product_ids and line.product_id in rule.product_ids)
    #                                 or
    #                                 (rule.category_ids and line.product_id.categ_id in rule.category_ids)
    #                         ):
    #                             continue
    #
    #                     # Minimum Price (Selling Price < Min Price)
    #                     if rule.minimum_price and line.price_unit < rule.minimum_price:
    #                         violation_messages.append(
    #                             f"Rule '{rule.name}': Price {line.price_unit} is below minimum {rule.minimum_price} for {line.product_id.display_name}."
    #                         )
    #
    #                     # Maximum Price (Selling Price > Max Price)
    #                     if rule.maximum_price and line.price_unit > rule.maximum_price:
    #                         violation_messages.append(
    #                             f"Rule '{rule.name}': Price {line.price_unit} exceeds maximum {rule.maximum_price} for {line.product_id.display_name}."
    #                         )
    #
    #         if violation_messages:
    #             order.rule_violated = True
    #             joined_violations = "\n".join(violation_messages)
    #
    #             if not self.env.user.has_group("bt_operation_rules.group_operation_rules_manager"):
    #                 raise UserError(f"Rule Violation:\n{joined_violations}")
    #
    #             return {
    #                 'type': 'ir.actions.act_window',
    #                 'name': 'Confirm Override',
    #                 'res_model': 'purchase.order.wizard',
    #                 'view_mode': 'form',
    #                 'view_id': self.env.ref('bt_purchase_rule.view_purchase_order_wizard_form').id,
    #                 'target': 'new',
    #                 'context': {
    #                     'default_order_id': order.id,
    #                     'default_warning_message': joined_violations
    #                 }
    #             }
    #
    #         # Normal confirmation message
    #         order.message_post(
    #             body="Order confirmed (No rules violated).",
    #             subtype_xmlid="mail.mt_note",
    #         )
    #
    #     return super().button_confirm()

    def button_confirm(self):
        if self.env.context.get('skip_rule_check'):
            return super().button_confirm()

        for order in self:
            order.rule_violated = False
            violation_messages = []

            rules = self.env['operation.rules'].search([
                ('module', '=', 'purchase'),
                ('state', '=', 'running')
            ])

            if rules:
                for line in order.order_line:
                    for rule in rules:

                        common_product = set(line.product_id.ids) & set(rule.product_ids.ids)
                        common_category = set(line.product_id.categ_id.ids) & set(rule.category_ids.ids)
                        if not (common_product or common_category):
                            continue

                if violation_messages:
                    order.rule_violated = True
                    joined_violations = "\n".join(violation_messages)

                    if not self.env.user.has_group("bt_operation_rules.group_operation_rules_manager"):
                        raise UserError(f"Rule Violation:\n{joined_violations}")

                    return {
                        'type': 'ir.actions.act_window',
                        'name': 'Confirm Override',
                        'res_model': 'purchase.order.wizard',
                        'view_mode': 'form',
                        'view_id': self.env.ref('bt_purchase_rule.view_purchase_order_wizard_form').id,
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

            return super().button_confirm()

















































    def action_create_invoice(self):
        for order in self:
            order.rule_violated = False
            violation_messages = []

            rules = self.env['operation.rules'].search([
                ('module', '=', 'purchase'),
                ('state', '=', 'running')
            ])

            if rules:
                rule_name = rules.mapped('name')
                for line in order.order_line:
                    for rule in rules:
                        if rule.product_ids or rule.category_ids:
                            if not (
                                    (rule.product_ids and line.product_id in rule.product_ids)
                                    or
                                    (rule.category_ids and line.product_id.categ_id in rule.category_ids)
                            ):
                                continue

                        # Minimum Price (Selling Price < Min Price)
                        if rule.minimum_price and line.price_unit < rule.minimum_price:
                            violation_messages.append(
                                f"Rule '{rule.name}': Price {line.price_unit} is below minimum {rule.minimum_price} for {line.product_id.display_name}."
                            )

                        # Maximum Price (Selling Price > Max Price)
                        if rule.maximum_price and line.price_unit > rule.maximum_price:
                            violation_messages.append(
                                f"Rule '{rule.name}': Price {line.price_unit} exceeds maximum {rule.maximum_price} for {line.product_id.display_name}."
                            )


            if violation_messages:
                order.rule_violated = True
                joined_violations = "\n".join(violation_messages)

                # Call super() to create invoices first
                invoices = super().action_create_invoice()
                if invoices.get('res_id'):
                    bill_id = invoices.get('res_id')
                    bill = self.env['account.move'].browse(bill_id)

                    bill.message_post(
                            body=Markup(
                                "<p><b>Order confirmed with rule violation override</b><br/>"
                                f"<b>Approved by:</b> {order.env.user.name}<br/>"
                                f"<b>Reason:</b> {order.override_reason}<br/>"
                                f"<b>Violations:</b><br/>"
                                f"{joined_violations.replace(chr(10), '<br/>')}"
                                f"<br/>Rules applied:{", ".join(rule_name)}"
                                + "</p>"
                            ),
                            subtype_xmlid="mail.mt_note",
                        )
            else:
                # No violations - create invoices
                invoices = super().action_create_invoice()
                if invoices.get('res_id'):
                    bill_id = invoices.get('res_id')
                    bill = self.env['account.move'].browse(bill_id)
                    bill.message_post(
                            body=Markup("Order confirmed (No rules violated).<br/>Rules applied:"
                                        f"{", ".join(rule_name)}"),
                            subtype_xmlid="mail.mt_note",
                        )

        return invoices

