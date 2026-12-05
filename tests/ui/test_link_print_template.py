from io import BytesIO

import pytest
from playwright.sync_api import Page, expect

from tests.ui import actions


def test_show_link_print_template_as_orga(page: Page, reset_database: None) -> None:
    actions.login(page, 1, "orga")
    page.get_by_role("link", name="Konfiguration").click()
    page.get_by_role("navigation", name="Konfigurationsbereich-Navigation").get_by_role(
        "link", name="Link-Aushang"
    ).click()
    expect(page.get_by_role("heading", name="Online-KüA-Plan")).to_be_visible()
    expect(page.get_by_role("heading", name="TestEvent")).to_be_visible()
    expect(page.get_by_role("document")).to_contain_text("http://localhost:9099/test")
    expect(page.get_by_role("checkbox", name="Passphrase anzeigen")).not_to_be_visible()
    expect(page.get_by_role("document")).not_to_contain_text("Passphrase für den KüA-Plan")

    qr_code = page.locator("#config-content").get_by_role("img")
    expect(qr_code).to_be_visible()


def test_scan_qr_code(page: Page, reset_database: None) -> None:
    try:
        import pyzbar.pyzbar
        from PIL import Image
    except ImportError as e:
        pytest.skip(str(e))

    actions.login(page, 1, "orga")
    page.get_by_role("link", name="Konfiguration").click()
    page.get_by_role("navigation", name="Konfigurationsbereich-Navigation").get_by_role(
        "link", name="Link-Aushang"
    ).click()

    screenshot_png_bytes = page.locator("#config-content").screenshot()
    image = Image.open(BytesIO(screenshot_png_bytes))
    result = pyzbar.pyzbar.decode(image)
    assert len(result) == 1
    assert result[0].type == "QRCODE"
    assert result[0].data == b"http://localhost:9099/test"


def test_link_print_template_without_slug(page: Page, reset_database: None) -> None:
    actions.login(page, 1, "admin")
    _set_event_slug(page, "")

    page.get_by_role("navigation", name="Konfigurationsbereich-Navigation").get_by_role(
        "link", name="Link-Aushang"
    ).click()
    expect(page.get_by_role("document")).to_contain_text("http://localhost:9099/ui/1")
    qr_code = page.locator("#config-content").get_by_role("img")
    expect(qr_code).to_be_visible()


def test_link_print_template_with_passphrase(page: Page, reset_database: None) -> None:
    actions.login(page, 1, "admin")

    page.get_by_role("link", name="Konfiguration").click()
    page.get_by_role("navigation", name="Konfigurationsbereich-Navigation").get_by_role(
        "link", name="Link-Aushang"
    ).click()
    expect(page.get_by_role("heading", name="Online-KüA-Plan")).to_be_visible()
    expect(page.get_by_role("heading", name="TestEvent")).to_be_visible()
    expect(page.get_by_role("document")).to_contain_text("http://localhost:9099/test")

    expect(page.get_by_role("checkbox", name="Passphrase anzeigen")).to_be_visible()
    expect(page.get_by_text("Passphrase für den KüA-Plan")).not_to_be_visible()

    qr_code = page.locator("#config-content").get_by_role("img")
    expect(qr_code).to_be_visible()

    page.get_by_role("checkbox", name="Passphrase anzeigen").check()
    expect(page.get_by_text("Passphrase für den KüA-Plan")).to_be_visible()
    expect(page.get_by_text("user")).to_be_visible()

    page.get_by_role("checkbox", name="Passphrase anzeigen").uncheck()
    expect(page.get_by_text("user")).not_to_be_visible()


def test_link_print_template_with_multiple_passphrases(page: Page, reset_database: None) -> None:
    actions.login(page, 1, "admin")

    page.get_by_role("link", name="Konfiguration").click()
    page.get_by_role("link", name="Passphrasen").click()
    page.get_by_role("link", name="Passphrase hinzufügen").click()
    page.get_by_role("textbox", name="Passphrase").fill("test-passphrase")
    page.get_by_role("combobox", name="Rolle/Berechtigung").select_option("User")
    page.get_by_role("button", name="Erstellen").click()

    page.get_by_role("navigation", name="Konfigurationsbereich-Navigation").get_by_role(
        "link", name="Link-Aushang"
    ).click()
    page.get_by_role("checkbox", name="Passphrase anzeigen").check()
    expect(page.get_by_text("Passphrase für den KüA-Plan")).to_be_visible()
    expect(page.locator("#passphrase-display-text")).to_be_visible()

    page.get_by_role("button", name="Passphrase auswählen").click()
    page.locator("#config-content").locator(".dropdown-menu").get_by_role("link", name="user").click()
    expect(page.locator("#config-content").locator(".dropdown-menu")).not_to_be_visible()
    expect(page.locator("#passphrase-display-text")).to_be_visible()
    expect(page.locator("#passphrase-display-text")).to_have_text("user")

    page.get_by_role("button", name="Passphrase auswählen").click()
    page.locator("#config-content").locator(".dropdown-menu").get_by_role("link", name="test-passphrase").click()
    expect(page.locator("#config-content").locator(".dropdown-menu")).not_to_be_visible()
    expect(page.locator("#passphrase-display-text")).to_be_visible()
    expect(page.locator("#passphrase-display-text")).to_have_text("test-passphrase")


def _set_event_slug(page: Page, slug: str) -> None:
    """Helper action to set the slug/short name of the current event on the event settings page.

    :param page: A Playwright browser page which is already logged in as an admin of the event and located at some page
        of the event.
    :param slug: The new event slug
    """
    page.get_by_role("link", name="Konfiguration").click()
    page.get_by_role("link", name="Veranstaltungs-Metadaten").click()
    page.get_by_role("textbox", name="Kürzel der Veranstaltung").fill(slug)
    page.get_by_role("button", name="Speichern").click()
    actions.check_success_toast(page)
