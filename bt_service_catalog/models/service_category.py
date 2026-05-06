from odoo import fields, models, api
from odoo.exceptions import ValidationError


class ServiceCategory(models.Model):
    _name = 'service.category'
    _description = 'Service Category'

    name = fields.Char(string="Category Name", required=True)
    service_ids = fields.One2many('service.catalog',
                                  'category_id',
                                  string="Service Catalogs")


    @api.constrains('name')
    def _check_unique_name(self):
        for record in self:
            domain = [('name', '=ilike', record.name), ('id', '!=', record.id)]
            if self.search_count(domain) > 0:
                raise ValidationError("A service category with the name '%s' already exists!" % record.name)
