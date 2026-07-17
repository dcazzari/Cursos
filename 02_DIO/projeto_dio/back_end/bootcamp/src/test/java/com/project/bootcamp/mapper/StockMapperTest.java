package com.project.bootcamp.mapper;

import com.project.bootcamp.model.Stock;
import com.project.bootcamp.model.dto.StockDTO;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.time.LocalDate;
import java.util.Arrays;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

class StockMapperTest {

    private StockMapper mapper;
    private LocalDate date;

    @BeforeEach
    void setUp() {
        mapper = new StockMapper();
        date = LocalDate.of(2021, 5, 20);
    }

    @Test
    void toEntityShouldCopyAllFields() {
        StockDTO dto = new StockDTO();
        dto.setId(7L);
        dto.setName("VALE3");
        dto.setPrice(88.5);
        dto.setDate(date);
        dto.setVariation(2.5);

        Stock entity = mapper.toEntity(dto);

        assertEquals(7L, entity.getId());
        assertEquals("VALE3", entity.getName());
        assertEquals(88.5, entity.getPrice());
        assertEquals(date, entity.getDate());
        assertEquals(2.5, entity.getVariation());
    }

    @Test
    void toDtoShouldCopyAllFields() {
        Stock entity = new Stock();
        entity.setId(9L);
        entity.setName("ITUB4");
        entity.setPrice(25.0);
        entity.setDate(date);
        entity.setVariation(-1.5);

        StockDTO dto = mapper.toDto(entity);

        assertEquals(9L, dto.getId());
        assertEquals("ITUB4", dto.getName());
        assertEquals(25.0, dto.getPrice());
        assertEquals(date, dto.getDate());
        assertEquals(-1.5, dto.getVariation());
    }

    @Test
    void toDtoShouldHandleNullFields() {
        Stock entity = new Stock();

        StockDTO dto = mapper.toDto(entity);

        assertNull(dto.getId());
        assertNull(dto.getName());
        assertNull(dto.getPrice());
        assertNull(dto.getDate());
        assertNull(dto.getVariation());
    }

    @Test
    void toDtoListShouldMapEveryElement() {
        Stock first = new Stock();
        first.setName("A");
        Stock second = new Stock();
        second.setName("B");

        List<StockDTO> dtos = mapper.toDto(Arrays.asList(first, second));

        assertEquals(2, dtos.size());
        assertEquals("A", dtos.get(0).getName());
        assertEquals("B", dtos.get(1).getName());
    }

    @Test
    void toDtoListShouldReturnEmptyForEmptyInput() {
        List<StockDTO> dtos = mapper.toDto(Arrays.<Stock>asList());

        assertEquals(0, dtos.size());
    }
}
