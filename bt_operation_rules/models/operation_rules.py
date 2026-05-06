from collections import Counter

from odoo import api, fields, models
from odoo.exceptions import UserError
from odoo.fields import Datetime


class OperationRules(models.Model):
    _name = "operation.rules"
    _description = "Operation Rules Model"
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string="Rule Name", required=True, tracking=True)
    module = fields.Selection([
        ('sales', 'Sales'),
        ('purchase', 'Purchase'),
        ('inventory', 'Inventory'),
        ('manufacturing', 'Manufacturing'),
    ], default='sales', tracking=True)
    minimum_price = fields.Monetary(string="Minimum price", currency_field="currency_id", tracking=True,
                                    help="minimum price for a product")
    maximum_price = fields.Monetary(string="Maximum price", currency_field="currency_id", tracking=True,
                                    help="Maximum price for a product")
    maximum_discount = fields.Float(string="Maximum discount", tracking=True,
                                    help="maximum discount that can be given for a product")

    currency_id = fields.Many2one('res.currency', string='Currency',
                                  default=lambda self: self.env.company.currency_id)

    max_transfer_quantity = fields.Float(string="Maximum transfer Quantity", tracking=True,
                                         help="The maximum allowed quantity for an internal transfer")
    max_unit_cost = fields.Monetary(currency_field="currency_id", string="Max unit cost",
                                    help="Maximum cost of a unit held in your warehouse")
    manufacturing_cost = fields.Monetary(string="Maximum manufacturing cost", currency_field="currency_id",
                                         tracking=True)

    product_ids = fields.Many2many('product.product', string="Product", tracking=True)
    category_ids = fields.Many2many('product.category', string="Category", tracking=True)

    state = fields.Selection([
        ("draft", "Draft"),
        ("preparing", "Preparing"),
        ("running", "Running"),
        ("outdated", "Outdated"),
        ("rejected", "Rejected"),
    ], default="draft", tracking=True)

    reject_reason = fields.Text(string="Reject Reason", tracking=True)
    running_date = fields.Datetime(string="Running Date")
    ending_date = fields.Datetime(string="Ending Date")
    count = []

    # _sql_constraints = [
    #     ('name_unique', 'UNIQUE(name)', 'Name must be unique.')
    # ]
    @api.constrains('name')
    def unique_name(self):
        for record in self:
            duplicate = self.search_count(
                [
                    ('name', '=', record.name),
                    ('id', '!=', record.id)
                ]
            )
            if duplicate:
                raise UserError("Rule Name must be Unique")

    # def action_submit(self):
    #     """works when rule submitted"""
    #     self.ensure_one()
    #     self.state = "preparing"
    #     self.message_post(
    #         body="Rule has been submitted for review."
    #     )
    def action_submit(self):
        for record in self:
            record.state = "preparing"
            record.message_post(
                body="Rule has been submitted for review."
            )

    # def action_approve(self):
    #     """works when rule approved"""
    #     self.ensure_one()
    #     self.state = "running"
    #     self.running_date = Datetime.now()
    #     self.message_post(
    #         body="Rule has been started and is now running."
    #     )
    def action_approve(self):
        for record in self:
            record.state = "running"
            record.running_date = Datetime.now()
            record.message_post(
                body="Rule has benn started and is now running."
            )

    # def action_terminate(self):
    #     """works when rule is terminated or outdated"""
    #     self.ensure_one()
    #     self.state = "outdated"
    #     self.ending_date = Datetime.now()
    #     self.message_post(
    #         body="Rule has been Stopped and is now outdated."
    #     )
    def action_terminate(self):
        for record in self:
            record.state = "outdated"
            record.ending_date = Datetime.now()
            record.message_post(
                body="Rule has been stopped and is now outdate."
            )

    # def action_reject(self):
    #     """works when rule is rejected"""
    #     self.ensure_one()
    #     if not self.reject_reason:
    #         return {
    #             'type':'ir.actions.client',
    #             'tag':'display_notification',
    #             'params':{
    #                 'title':'Rejection reason required',
    #                 'message':'please enter rejection reason',
    #                 'timeout':4000,
    #             }
    #         }
    #     else:
    #         self.state = "rejected"
    #         self.message_post(
    #         body="Rule was rejected."
    #     )
    def action_reject(self):
        for record in self:
            if not record.reject_reason:
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': 'Rejection reason required',
                        'message': 'Please enter a rejection reason',
                        'timeout': '4000',
                    }
                }
            else:
                record.state = "rejected"
                record.message_post(
                    body="Rule was rejected."
                )

    # @api.constrains('minimum_price','maximum_price')
    # def price_check(self):
    #     for record in self:
    #         if record.minimum_price > record.maximum_price:
    #             raise UserError("Minimum price cannot be greater than maximum_price")
    @api.constrains('minimum_price', 'maximum_price')
    def price_check(self):
        self.ensure_one()
        if self.minimum_price > self.maximum_price:
            raise UserError("Minimum price cannot be greater than Maximum price.")

    #
    # @api.constrains('state','module','category_ids','product_ids')
    # def sale_rule_checker(self):
    #     """Function to check whether a sale rule already exists for product and category"""
    #     for record in self:
    #         if record.module!='sales' or record.state!='running':
    #             continue
    #
    #         sale_rules = self.env['operation.rules'].search([
    #                 ('module', '=', 'sales'),
    #                 ('state', '=', 'running'),
    #                 ('id','!=',record.id)
    #
    #             ])
    #         #convert many2many field ids to sets
    #         record_product_ids = set(record.product_ids.ids)
    #         record_category_ids = set(record.category_ids.ids)
    #
    #         for rule in sale_rules:
    #             rule_product_ids = set(rule.product_ids.ids)
    #             rule_category_ids = set(rule.category_ids.ids)
    #             #Do set intersection to find if rule already exist for product
    #             if record_product_ids and rule_product_ids:
    #                 conflict_product_ids = record_product_ids & rule_product_ids
    #                 if conflict_product_ids:
    #                     products = self.env['product.product'].browse(list(conflict_product_ids))
    #                     raise UserError(
    #                         f"A sale rule already exists for this product: {', '.join(products.mapped('name'))}"
    #                     )
    #
    #             # Do set intersection to find if rule already exist for category
    #             if record_category_ids and rule_category_ids:
    #                 conflict_category_ids = record_category_ids & rule_category_ids
    #                 if conflict_category_ids:
    #                     category = self.env['product.category'].browse(list(conflict_category_ids))
    #                     raise UserError(
    #                         f"A sale rule already exists for this category: {', '.join(category.mapped('name'))}"
    #                     )

    @api.constrains('state', 'module', 'category_ids', 'product_ids')
    def sale_rule_checker(self):
        for record in self:
            if record.module != 'sales' or record.state != 'running':
                continue

            sale_rules = self.search([
                ('module', '=', 'sales'),
                ('state', '=', 'running'),
                ('id', '!=', record.id)
            ])

            record_products = Counter(record.product_ids.ids)
            record_categorys = Counter(record.category_ids.ids)

            for rule in sale_rules:
                rule_products = Counter(rule.product_ids.ids)
                rule_categorys = Counter(rule.category_ids.ids)

                if record_products and rule_products:
                    common_product = record_products & rule_products
                    if common_product:
                        product_keys = list(common_product.keys())
                        product = self.env['product.product'].browse(product_keys).mapped('name')
                        raise UserError(f"A Sale rule {rule.name} already exist for this Products: {product}")
                if record_categorys and rule_categorys:
                    common_category = record_categorys & rule_categorys
                    if common_category:
                        category_keys = list(common_category.keys())
                        category = self.env['product.category'].browse(category_keys).mapped('name')
                        raise UserError(f"A Sale rule {rule.name} already exist for this Category: {category}")

    # @api.constrains('state','module','category_ids','product_ids')
    # def purchase_rule_checker(self):
    #     """Function to check whether a purchase rule already exists for product and category"""
    #     for record in self:
    #         if record.module!='purchase' or record.state!='running':
    #             continue
    #
    #         purchase_rules = self.env['operation.rules'].search([
    #                 ('module', '=', 'purchase'),
    #                 ('state', '=', 'running'),
    #                 ('id','!=',record.id)
    #
    #             ])
    #         #convert many2many field ids to sets
    #         record_product_ids = set(record.product_ids.ids)
    #         record_category_ids = set(record.category_ids.ids)
    #
    #         for rule in purchase_rules:
    #             rule_product_ids = set(rule.product_ids.ids)
    #             rule_category_ids = set(rule.category_ids.ids)
    #             #Do set intersection to find if rule already exist for product
    #             if record_product_ids and rule_product_ids:
    #                 conflict_product_ids = record_product_ids & rule_product_ids
    #                 if conflict_product_ids:
    #                     products = self.env['product.product'].browse(list(conflict_product_ids))
    #                     raise UserError(
    #                         f"A purchase rule already exists for this product: {', '.join(products.mapped('name'))}"
    #                     )
    #
    #             # Do set intersection to find if rule already exist for category
    #             if record_category_ids and rule_category_ids:
    #                 conflict_category_ids = record_category_ids & rule_category_ids
    #                 if conflict_category_ids:
    #                     category = self.env['product.category'].browse(list(conflict_category_ids))
    #                     raise UserError(
    #                         f"A purchase rule already exists for this category: {', '.join(category.mapped('name'))}"
    #                     )

    @api.constrains('state', 'module', 'category_ids', 'product_ids')
    def purchase_rule_checker(self):
        for record in self:
            if record.module != 'purchase' or record.state != 'running':
                continue

            purchase_rules = self.search([
                ('module', '=', 'purchase'),
                ('state', '=', 'running'),
                ('id', '!=', record.id)
            ])

            record_products = Counter(record.product_ids.ids)
            record_categorys = Counter(record.category_ids.ids)

            for rule in purchase_rules:
                rule_products = Counter(rule.product_ids.ids)
                rule_categorys = Counter(rule.category_ids.ids)

                if record_products and rule_products:
                    common_product = record_products & rule_products
                    if common_product:
                        product_keys = list(common_product.keys())
                        product = self.env['product.product'].browse(product_keys).mapped('name')
                        raise UserError(f"A Purchase rule {rule.name} already exist for this Products: {product}")
                if record_categorys and rule_categorys:
                    common_category = record_categorys & rule_categorys
                    if common_category:
                        category_keys = list(common_category.keys())
                        category = self.env['product.category'].browse(category_keys).mapped('name')
                        raise UserError(f"A Purchase rule {rule.name} already exist for this Category: {category}")

    # @api.constrains('state', 'module', 'category_ids', 'product_ids')
    # def manufacturing_rule_checker(self):
    #     """Function to check whether a manufacturing rule already exists for product and category"""
    #     for record in self:
    #         if record.module != 'manufacturing' or record.state != 'running':
    #             continue
    #
    #         manufacturing_rules = self.env['operation.rules'].search([
    #             ('module', '=', 'manufacturing'),
    #             ('state', '=', 'running'),
    #             ('id', '!=', record.id)
    #
    #         ])
    #         # convert many2many field ids to sets
    #         record_product_ids = set(record.product_ids.ids)
    #         record_category_ids = set(record.category_ids.ids)
    #
    #         for rule in manufacturing_rules:
    #             rule_product_ids = set(rule.product_ids.ids)
    #             rule_category_ids = set(rule.category_ids.ids)
    #             # Do set intersection to find if rule already exist for product
    #             if record_product_ids and rule_product_ids:
    #                 conflict_product_ids = record_product_ids & rule_product_ids
    #                 if conflict_product_ids:
    #                     products = self.env['product.product'].browse(list(conflict_product_ids))
    #                     raise UserError(
    #                         f"A Manufacturing rule already exists for this product: {', '.join(products.mapped('name'))}"
    #                     )
    #
    #             # Do set intersection to find if rule already exist for category
    #             if record_category_ids and rule_category_ids:
    #                 conflict_category_ids = record_category_ids & rule_category_ids
    #                 if conflict_category_ids:
    #                     category = self.env['product.category'].browse(list(conflict_category_ids))
    #                     raise UserError(
    #                         f"A Manufacturing rule already exists for this category: {', '.join(category.mapped('name'))}"
    #                     )

    @api.constrains('state', 'module', 'category_ids', 'product_ids')
    def manufacturing_rule_checker(self):
        for record in self:
            if record.module!='manufacturing' or record.state!='running':
                continue

            manufacture_rules = self.search([
                ('module', '=', 'manufacturing'),
                ('state', '=', 'running'),
                ('id','!=',record.id)
            ])

            record_products = Counter(record.product_ids.ids)
            record_categorys = Counter(record.category_ids.ids)

            for rule in manufacture_rules:
                rule_products = Counter(rule.product_ids.ids)
                rule_categorys = Counter(rule.category_ids.ids)

                if record_products and rule_products:
                    common_product = record_products & rule_products
                    if common_product:
                        product_keys = list(common_product.keys())
                        product = self.env['product.product'].browse(product_keys).mapped('name')
                        raise UserError(f"A Manufacturing rule {rule.name} already exist for this Products: {product}")
                if record_categorys and rule_categorys:
                    common_category = record_categorys & rule_categorys
                    if common_category:
                        category_keys = list(common_category.keys())
                        category = self.env['product.category'].browse(category_keys).mapped('name')
                        raise UserError(f"A Manufacturing rule {rule.name} already exist for this Category: {category}")

    # @api.constrains('state', 'module', 'category_ids', 'product_ids')
    # def inventory_rule_checker(self):
    #     """Function to check whether a manufacturing rule already exists for product and category"""
    #     for record in self:
    #         if record.module != 'inventory' or record.state != 'running':
    #             continue
    #
    #         inventory_rules = self.env['operation.rules'].search([
    #             ('module', '=', 'inventory'),
    #             ('state', '=', 'running'),
    #             ('id', '!=', record.id)
    #
    #         ])
    #         # convert many2many field ids to sets
    #         record_product_ids = set(record.product_ids.ids)
    #         record_category_ids = set(record.category_ids.ids)
    #
    #         for rule in inventory_rules:
    #             rule_product_ids = set(rule.product_ids.ids)
    #             rule_category_ids = set(rule.category_ids.ids)
    #             # Do set intersection to find if rule already exist for product
    #             if record_product_ids and rule_product_ids:
    #                 conflict_product_ids = record_product_ids & rule_product_ids
    #                 if conflict_product_ids:
    #                     products = self.env['product.product'].browse(list(conflict_product_ids))
    #                     raise UserError(
    #                         f"A Inventory rule already exists for this product: {', '.join(products.mapped('name'))}"
    #                     )
    #
    #             # Do set intersection to find if rule already exist for category
    #             if record_category_ids and rule_category_ids:
    #                 conflict_category_ids = record_category_ids & rule_category_ids
    #                 if conflict_category_ids:
    #                     category = self.env['product.category'].browse(list(conflict_category_ids))
    #                     raise UserError(
    #                         f"A Inventory rule already exists for this category: {', '.join(category.mapped('name'))}"
    #                     )

    @api.constrains('state', 'module', 'category_ids', 'product_ids')
    def inventory_rule_checker(self):
        for record in self:
            if record.module!='inventory' or record.state!='running':
                continue

            inventory_rules = self.search([
                ('module', '=', 'inventory'),
                ('state', '=', 'running'),
                ('id','!=',record.id)
            ])

            record_products = Counter(record.product_ids.ids)
            record_categorys = Counter(record.category_ids.ids)

            for rule in inventory_rules:
                rule_products = Counter(rule.product_ids.ids)
                rule_categorys = Counter(rule.category_ids.ids)

                if record_products and rule_products:
                    common_product = record_products & rule_products
                    if common_product:
                        product_keys = list(common_product.keys())
                        product = self.env['product.product'].browse(product_keys).mapped('name')
                        raise UserError(f"A Inventory rule {rule.name} already exist for this Products: {product}")
                if record_categorys and rule_categorys:
                    common_category = record_categorys & rule_categorys
                    if common_category:
                        category_keys = list(common_category.keys())
                        category = self.env['product.category'].browse(category_keys).mapped('name')
                        raise UserError(f"A Inventory rule {rule.name} already exist for this Category: {category}")
