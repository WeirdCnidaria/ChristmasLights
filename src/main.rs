use rs_ws281x::{ControllerBuilder, ChannelBuilder, StripType};

fn main() {
    const NUMBER_OF_LEDS: i32 = 50;
    const DATA_PIN: i32 = 10;

    println!("This code is a test.");

    let mut controller = ControllerBuilder::new()
        .freq(800000)
        .dma(10)
        .channel(
            0,
            ChannelBuilder::new()
                .pin(DATA_PIN)
                .count(NUMBER_OF_LEDS)
                .strip_type(StripType::Ws2811Rgb)
                .build(),
        )
        .build()
        .unwrap();

    let leds = controller.leds_mut(0);

    leds[0] = [255, 0, 0, 0];
    leds[1] = [0, 255, 0, 0];
    leds[2] = [0, 0, 255, 0];

    controller.render();
}
