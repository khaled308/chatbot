def apply_list_params(statement, model, params, search_column):
    if params.search:
        statement = statement.where(
            search_column.icontains(params.search, autoescape=True)
        )

    sort_column = getattr(model, params.sorted_by)

    return (
        statement.order_by(sort_column.desc(), model.id.desc())
        .limit(params.limit)
        .offset(params.offset)
    )
