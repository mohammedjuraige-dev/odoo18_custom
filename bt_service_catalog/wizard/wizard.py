from odoo import models, fields, api


class Wizard(models.TransientModel):
    _name = 'wizard'
    _description = 'Wizard for catalog'

    category_name = fields.Char()
    service_name = fields.Char()

    @api.model
    def default_get(self, fields):
        res = super(Wizard, self).default_get(fields)
        active_id = self.env.context.get('active_id')
        if active_id and self.env.context.get('active_model') == 'service.catalog':
            catalog = self.env['service.catalog'].browse(active_id)
            if 'service_name' in fields and not res.get('service_name'):
                res['service_name'] = catalog.name
            if 'category_name' in fields and not res.get('category_name'):
                res['category_name'] = "Category for %s" % catalog.name
        return res

    def confirm(self):
        self.ensure_one()
        # category = self.env['service.category'].search([('name', '=ilike', self.category_name)], limit=1)

        # if not category:
        category = self.env['service.category'].create({
            'name': self.category_name,
        })
        active_id = self.env.context.get('active_id')

        if active_id:
            # catalog = self.env['service.catalog'].search([('id', '=', active_id)], limit=1)
            # print(catalog)
            catalog = self.env['service.catalog'].browse(active_id)

            print(catalog)
            catalog.category_id = category.id

        return {'type': 'ir.actions.act_window_close'}
