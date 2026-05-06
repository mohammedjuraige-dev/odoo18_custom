from odoo import models, fields


class CategoryMasterData(models.Model):
    _name = 'category.master.data'
    _description = 'Category Master Data Model'

    name = fields.Char(string='Category Name')
    asset_ids = fields.One2many('asset.management','category_id',string='Asset IDs')
