from odoo import fields, models
from odoo.exceptions import UserError


class ServiceCatalog(models.Model):
    _name = 'service.catalog'
    _description = 'Service Catalog'

    name = fields.Char(string="Service Name", required=True)
    category_id = fields.Many2one('service.category', string="Category")
    description = fields.Text(string="Description")
    active = fields.Boolean(default=True)

    company_id = fields.Many2one('res.company', string="Company")

    def action_my_wizard(self):
        self.ensure_one()
        if self.category_id:
            raise UserError(
                f"This service {self.name} already has a category called: {self.category_id.name}")
        return {
            'type': 'ir.actions.act_window',
            'name': 'catalog wizard',
            'res_model': 'wizard',
            'view_mode': 'form',
            'view_id': self.env.ref('bt_service_catalog.view_wizard_form').id,
            'target': 'new',
            'context': {
                'active_id': self.id,
                'default_category_name': "Category for %s" % (self.name),
                'default_service_name': self.name,
            },

        }
