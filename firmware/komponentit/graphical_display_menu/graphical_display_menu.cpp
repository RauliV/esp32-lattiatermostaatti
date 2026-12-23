#include "graphical_display_menu.h"
#include "esphome/core/hal.h"
#include "esphome/core/helpers.h"
#include "esphome/core/log.h"
#include <cstdlib>
#include "esphome/components/display/display.h"

namespace esphome::graphical_display_menu {

ESPHOME_LOG_TAG(TAG, "graphical_display_menu");

void GraphicalDisplayMenu::setup() {
  if (this->display_ != nullptr) {
    display::display_writer_t writer = [this](display::Display &it) { this->draw_menu(); };
    this->display_page_ = make_unique<display::DisplayPage>(writer);
  }

  if (!this->menu_item_value_.has_value()) {
    this->menu_item_value_ = [](const MenuItemValueArguments *it) {
      std::string label;
      if (it->is_item_selected && it->is_menu_editing) {
        label.append(">");
        label.append(it->item->get_value_text());
        label.append("<");
      } else {
        label.append(it->item->get_value_text());
      }
      return label;
    };
  }

  display_menu_base::DisplayMenuComponent::setup();
}

void GraphicalDisplayMenu::dump_config() {
  ESP_LOGCONFIG(
      TAG,
      "Graphical Display Menu\n"
      "  Has Display: %s\n"
      "  Popup Mode: %s\n"
      "  Advanced Drawing Mode: %s\n"
      "  Has Font: %s\n"
      "  Mode: %s\n"
      "  Active: %s\n"
      "  Menu items:",
      YESNO(this->display_ != nullptr), YESNO(this->display_ != nullptr), YESNO(this->display_ == nullptr),
      YESNO(this->font_ != nullptr),
      this->mode_ == display_menu_base::MENU_MODE_ROTARY ? LOG_STR_LITERAL("Rotary") : LOG_STR_LITERAL("Joystick"),
      YESNO(this->active_));
  for (size_t i = 0; i < this->displayed_item_->items_size(); i++) {
    auto *item = this->displayed_item_->get_item(i);
    ESP_LOGCONFIG(TAG, "  %i: %s (Type: %s, Immediate Edit: %s)", i, item->get_text().c_str(),
                  LOG_STR_ARG(display_menu_base::menu_item_type_to_string(item->get_type())),
                  YESNO(item->get_immediate_edit()));
  }
}

void GraphicalDisplayMenu::on_before_show() {
  if (this->display_ != nullptr) {
    this->previous_display_page_ = this->display_->get_active_page();
    this->display_->show_page(this->display_page_.get());
    this->display_->clear();
  } else {
    this->update();
  }
}

void GraphicalDisplayMenu::on_before_hide() {
  if (this->previous_display_page_ != nullptr) {
    this->display_->show_page((display::DisplayPage *) this->previous_display_page_);
    this->display_->clear();
    this->update();
    this->previous_display_page_ = nullptr;
  } else {
    this->update();
  }
}

void GraphicalDisplayMenu::draw_and_update() {
  this->update();

  // If we're in advanced drawing mode we won't have a display and will instead require the update callback to do
  // our drawing
  if (this->display_ != nullptr) {
    draw_menu();
  }
}

void GraphicalDisplayMenu::draw_menu() {
  if (this->display_ == nullptr) {
    ESP_LOGE(TAG, "draw_menu() called without a display_. This is only available when using the menu in pop up mode");
    return;
  }
  display::Rect bounds(0, 0, this->display_->get_width(), this->display_->get_height());
  this->draw_menu_internal_(this->display_, &bounds);
}

void GraphicalDisplayMenu::draw(display::Display *display, const display::Rect *bounds) {
  this->draw_menu_internal_(display, bounds);
}

// Muokattu ESPHome 2026.12.0:n komponentista (23.12.2026): rivit ilman väliä ja vain kokonaisina,
// arvo oikeassa reunassa. 64 px / 16 px = 4 riviä.
void GraphicalDisplayMenu::draw_menu_internal_(display::Display *display, const display::Rect *bounds) {
  const int count = static_cast<int>(this->displayed_item_->items_size());
  int x1, y1, width, row_height;
  display->get_text_bounds(0, 0, "A", this->font_, display::TextAlign::TOP_LEFT, &x1, &y1, &width, &row_height);
  if (count == 0 || row_height <= 0)
    return;
  const int rows = std::max(1, bounds->h / row_height);

  // Valittu rivi näkyy aina, ja sen jälkeen seuraava rivi, jos sellainen on.
  int first = rows > 1 ? static_cast<int>(this->cursor_index_) - rows + 2 : static_cast<int>(this->cursor_index_);
  first = std::max(0, std::min(first, count - rows));

  display->start_clipping(*bounds);
  display->filled_rectangle(bounds->x, bounds->y, bounds->w, bounds->h, this->background_color_);
  for (int i = first; i < std::min(count, first + rows); i++) {
    display::Rect row(bounds->x, bounds->y + (i - first) * row_height, bounds->w, row_height);
    this->draw_item_(display, this->displayed_item_->get_item(i), &row, i == this->cursor_index_);
  }
  display->end_clipping();
}

inline void GraphicalDisplayMenu::draw_item_(display::Display *display, const display_menu_base::MenuItem *item,
                                             const display::Rect *bounds, const bool selected) {
  const auto background_color = selected ? this->foreground_color_ : this->background_color_;
  const auto foreground_color = selected ? this->background_color_ : this->foreground_color_;

  display->filled_rectangle(bounds->x, bounds->y, bounds->w, bounds->h, background_color);
  display->print(bounds->x + 1, bounds->y, this->font_, foreground_color, display::TextAlign::TOP_LEFT,
                 item->get_text().c_str(), background_color);

  if (item->has_value()) {
    MenuItemValueArguments args(item, selected, this->editing_);
    const std::string value = this->menu_item_value_.value(&args);
    int x1, y1, width, height;
    display->get_text_bounds(0, 0, value.c_str(), this->font_, display::TextAlign::TOP_LEFT, &x1, &y1, &width, &height);
    // Arvo piirretään viimeisenä, joten se näkyy aina kokonaan, vaikka teksti olisi liian pitkä.
    const int x = bounds->x + bounds->w - 1 - width;
    display->filled_rectangle(x - 2, bounds->y, bounds->x + bounds->w - (x - 2), bounds->h, background_color);
    display->print(x, bounds->y, this->font_, foreground_color, display::TextAlign::TOP_LEFT, value.c_str(),
                   background_color);
  }
}

void GraphicalDisplayMenu::draw_item(const display_menu_base::MenuItem *item, const uint8_t row, const bool selected) {
  ESP_LOGE(TAG, "draw_item(MenuItem *item, uint8_t row, bool selected) called. The graphical_display_menu specific "
                "draw_item should be called.");
}

void GraphicalDisplayMenu::nappi_palaa() {
  if (!this->check_healthy_and_active_())
    return;
  if (this->editing_) {
    this->finish_editing_();
    this->draw_and_update();
  } else if (this->leave_menu_()) {
    this->draw_and_update();
  } else {
    this->hide();
  }
}

void GraphicalDisplayMenu::update() { this->on_redraw_callbacks_.call(this); }

}  // namespace esphome::graphical_display_menu
