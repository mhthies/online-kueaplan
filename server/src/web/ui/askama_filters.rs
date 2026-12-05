/// Convert a Markdown string to HTML
///
/// This filter is based on the comrak Markdown parser (https://docs.rs/comrak/latest/comrak/).
/// Most of the comrak GFM extensions are enabled.
/// In addition, we increase the heading level of all Markdown headings by 3, i.e. h1 becomes h4,
/// h2 becomes h5 and all additional headings become h6.
#[askama::filter_fn]
pub fn markdown(
    input: &str,
    _: &dyn askama::Values,
) -> askama::Result<askama::filters::Safe<String>> {
    let arena = comrak::Arena::new();
    let options = comrak::options::Options::builder()
        .extension(
            comrak::options::Extension::builder()
                .strikethrough(true)
                .table(true)
                .footnotes(true)
                .underline(true)
                .autolink(true)
                .build(),
        )
        .render(comrak::options::Render::builder().escape(true).build())
        .build();
    let ast_root = comrak::parse_document(&arena, input, &options);

    markdown_increase_heading_level(ast_root, 3);

    let mut html = String::new();
    comrak::format_html(ast_root, &options, &mut html)?;
    Ok(askama::filters::Safe(html))
}

/// Helper function to increase the heading level of all headings in the given comrak AST.
///
/// Params
/// ======
/// * `ast_root` root of the comrak abstract syntax tree, parsed from the markdown document. The
///   heading nodes of the AST are changed in-place.
/// * `increase_by` amount of levels to add to each heading. I.e. with `increase_by = 2`, h1 becomes
///   h3 and h2 becomes h4 and so on.
fn markdown_increase_heading_level<'a>(ast_root: &'a comrak::nodes::AstNode<'a>, increase_by: u8) {
    for node in ast_root.descendants() {
        if let comrak::nodes::NodeValue::Heading(ref mut heading) = node.data.borrow_mut().value {
            heading.level = (heading.level + increase_by).clamp(1, 6);
        }
    }
}

/// Shorten a text to the given `length` by replacing any additional characters with an ellipsis
/// character ("…").
#[askama::filter_fn]
pub fn ellipsis(value: &str, _: &dyn askama::Values, length: usize) -> askama::Result<String> {
    if value.chars().count() > length {
        Ok(format!(
            "{}…",
            value.chars().take(length - 1).collect::<String>()
        ))
    } else {
        Ok(value.to_owned())
    }
}

/// Ternary operator for &str as an askama filter.
///
/// Usage: `{{ condition_variable|then_else("Then String", "Else String") }}`
///
/// For simple use cases like this, askama's if-else syntax should be used instead. However, the
/// ternary filter is useful when string literals are used as function/filter/macro parameters.
#[askama::filter_fn]
pub fn then_else<'a>(
    condition: bool,
    _: &dyn askama::Values,
    then_value: &'a str,
    else_value: &'a str,
) -> askama::Result<&'a str> {
    Ok(if condition { then_value } else { else_value })
}

/// Get the number of lines (delimited by '\n') in the string
#[askama::filter_fn]
pub fn count_lines(text: &str, _: &dyn askama::Values) -> askama::Result<usize> {
    if text.is_empty() {
        Ok(0)
    } else {
        Ok(text.split('\n').count())
    }
}

/// Get the first line of a string (prefix until the first occurrence of '\n')
#[askama::filter_fn]
pub fn first_line<'a>(text: &'a str, _: &dyn askama::Values) -> askama::Result<&'a str> {
    Ok(text
        .split_once('\n')
        .map(|(first, _rest)| first)
        .unwrap_or(text))
}

/// Get all except for the first line of a string (everything after the first occurrence of '\n')
#[askama::filter_fn]
pub fn skip_first_line<'a>(text: &'a str, _: &dyn askama::Values) -> askama::Result<&'a str> {
    Ok(text
        .split_once('\n')
        .map(|(_first, rest)| rest)
        .unwrap_or(""))
}
